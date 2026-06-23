from __future__ import annotations

import random
from dataclasses import dataclass
from statistics import mean
from typing import Sequence

from alg_genetic.models import City, GAConfig
from alg_genetic.tsp import Route, create_population, distance_matrix, route_distance


@dataclass(frozen=True)
class GenerationStats:
    generation: int
    best_distance: float
    mean_distance: float
    worst_distance: float
    global_best_distance: float
    diversity: float
    unique_routes: int
    stagnation_count: int
    population_size: int
    pre_cut_population_size: int
    cut_count: int
    population_round: int

    def to_row(self) -> dict[str, int | float]:
        return {
            "generation": self.generation,
            "best_distance": self.best_distance,
            "mean_distance": self.mean_distance,
            "worst_distance": self.worst_distance,
            "global_best_distance": self.global_best_distance,
            "diversity": self.diversity,
            "unique_routes": self.unique_routes,
            "stagnation_count": self.stagnation_count,
            "population_size": self.population_size,
            "pre_cut_population_size": self.pre_cut_population_size,
            "cut_count": self.cut_count,
            "population_round": self.population_round,
        }


@dataclass(frozen=True)
class GeneticAlgorithmResult:
    best_route: Route
    best_distance: float
    history: list[GenerationStats]
    config: GAConfig
    cities: list[City]


def tournament_selection(
    population: Sequence[Route],
    distances_by_route: dict[tuple[int, ...], float],
    tournament_size: int,
    rng: random.Random,
) -> Route:
    competitors = rng.sample(list(population), tournament_size)
    winner = min(competitors, key=lambda route: distances_by_route[tuple(route)])
    return winner[:]


def ordered_crossover(parent_a: Sequence[int], parent_b: Sequence[int], rng: random.Random) -> Route:
    size = len(parent_a)
    start, end = sorted(rng.sample(range(size), 2))
    child: list[int | None] = [None] * size
    child[start : end + 1] = parent_a[start : end + 1]

    insert_at = (end + 1) % size
    inherited = set(child[start : end + 1])

    for city in parent_b:
        if city in inherited:
            continue
        child[insert_at] = city
        insert_at = (insert_at + 1) % size

    return [int(city) for city in child]


def swap_mutation(route: Sequence[int], mutation_rate: float, rng: random.Random) -> Route:
    mutated = list(route)
    if rng.random() < mutation_rate:
        first, second = rng.sample(range(len(mutated)), 2)
        mutated[first], mutated[second] = mutated[second], mutated[first]
    return mutated


def _population_distances(population: Sequence[Route], distances: Sequence[Sequence[float]]) -> dict[tuple[int, ...], float]:
    return {tuple(route): route_distance(route, distances) for route in population}


def route_diversity(population: Sequence[Route]) -> float:
    if len(population) < 2:
        return 0.0

    route_size = len(population[0])
    if route_size == 0:
        return 0.0

    total_distance = 0
    pair_count = 0
    for first_index, first_route in enumerate(population[:-1]):
        for second_route in population[first_index + 1 :]:
            total_distance += sum(first_city != second_city for first_city, second_city in zip(first_route, second_route))
            pair_count += 1

    return total_distance / (pair_count * route_size)


def _generation_stats(
    generation: int,
    route_distances: Sequence[float],
    global_best_distance: float,
    diversity: float,
    unique_routes: int,
    stagnation_count: int,
    population_size: int,
    pre_cut_population_size: int,
    cut_count: int,
    population_round: int,
) -> GenerationStats:
    return GenerationStats(
        generation=generation,
        best_distance=min(route_distances),
        mean_distance=mean(route_distances),
        worst_distance=max(route_distances),
        global_best_distance=global_best_distance,
        diversity=diversity,
        unique_routes=unique_routes,
        stagnation_count=stagnation_count,
        population_size=population_size,
        pre_cut_population_size=pre_cut_population_size,
        cut_count=cut_count,
        population_round=population_round,
    )


def _population_limit(config: GAConfig) -> int:
    return config.population_limit or config.population_size


def _random_cut(population: Sequence[Route], target_size: int, rng: random.Random) -> tuple[list[Route], int]:
    if len(population) <= target_size:
        return [route[:] for route in population], 0

    survivors = rng.sample(list(population), target_size)
    return [route[:] for route in survivors], len(population) - target_size


def run_genetic_algorithm(cities: Sequence[City], config: GAConfig) -> GeneticAlgorithmResult:
    config.validate()
    if len(cities) < 3:
        raise ValueError("O TSP precisa de pelo menos 3 cidades.")

    rng = random.Random(config.seed)
    distances = distance_matrix(cities, metric=config.distance_metric)
    population = create_population(len(cities), config.population_size, rng)

    distances_by_route = _population_distances(population, distances)
    best_route = min(population, key=lambda route: distances_by_route[tuple(route)])[:]
    best_distance = distances_by_route[tuple(best_route)]
    history: list[GenerationStats] = []
    effective_population_limit = _population_limit(config)
    pre_cut_population_size = len(population)
    cut_count = 0
    stagnation_count = 0

    for generation in range(config.generations + 1):
        current_distances = [distances_by_route[tuple(route)] for route in population]
        generation_best = min(population, key=lambda route: distances_by_route[tuple(route)])
        generation_best_distance = distances_by_route[tuple(generation_best)]

        if generation_best_distance < best_distance:
            best_route = generation_best[:]
            best_distance = generation_best_distance
            stagnation_count = 0
        elif generation > 0:
            stagnation_count += 1

        history.append(
            _generation_stats(
                generation,
                current_distances,
                best_distance,
                route_diversity(population),
                len({tuple(route) for route in population}),
                stagnation_count,
                len(population),
                pre_cut_population_size,
                cut_count,
                generation,
            )
        )

        if generation == config.generations:
            break
        if config.early_stop_rounds is not None and stagnation_count >= config.early_stop_rounds:
            break

        ranked = sorted(population, key=lambda route: distances_by_route[tuple(route)])
        next_population = [route[:] for route in ranked[: config.elite_size]]

        while len(next_population) < effective_population_limit:
            parent_a = tournament_selection(population, distances_by_route, config.tournament_size, rng)
            parent_b = tournament_selection(population, distances_by_route, config.tournament_size, rng)
            child = ordered_crossover(parent_a, parent_b, rng)
            child = swap_mutation(child, config.mutation_rate, rng)
            next_population.append(child)

        pre_cut_population_size = len(next_population)
        population, cut_count = _random_cut(next_population, config.population_size, rng)
        distances_by_route = _population_distances(population, distances)

    return GeneticAlgorithmResult(
        best_route=best_route,
        best_distance=best_distance,
        history=history,
        config=config,
        cities=list(cities),
    )
