from __future__ import annotations

import random
from collections import Counter
from dataclasses import dataclass
from math import floor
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
    parent_count: int
    couple_count: int
    child_count: int
    population_size: int
    pre_cut_population_size: int
    survivor_batches: int
    protected_count: int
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
            "parent_count": self.parent_count,
            "couple_count": self.couple_count,
            "child_count": self.child_count,
            "population_size": self.population_size,
            "pre_cut_population_size": self.pre_cut_population_size,
            "survivor_batches": self.survivor_batches,
            "protected_count": self.protected_count,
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


def canonical_route(route: Sequence[int]) -> tuple[int, ...]:
    if not route:
        return ()

    forward = tuple(route)
    backward = tuple(reversed(route))
    forward_start = forward.index(min(forward))
    backward_start = backward.index(min(backward))
    normalized_forward = forward[forward_start:] + forward[:forward_start]
    normalized_backward = backward[backward_start:] + backward[:backward_start]
    return min(normalized_forward, normalized_backward)


def _route_edges(route: Sequence[int]) -> frozenset[frozenset[int]]:
    return frozenset(
        frozenset((route[index], route[(index + 1) % len(route)]))
        for index in range(len(route))
    )


def route_diversity(population: Sequence[Route]) -> float:
    if len(population) < 2:
        return 0.0

    route_size = len(population[0])
    if route_size == 0:
        return 0.0

    edge_frequencies = Counter(
        edge
        for route in population
        for edge in _route_edges(route)
    )
    pair_count = len(population) * (len(population) - 1) / 2
    shared_edges = sum(frequency * (frequency - 1) / 2 for frequency in edge_frequencies.values())
    return 1 - (shared_edges / (pair_count * route_size))


def create_children(
    parent_a: Sequence[int],
    parent_b: Sequence[int],
    mutation_rate: float,
    rng: random.Random,
) -> tuple[Route, Route]:
    child_a = ordered_crossover(parent_a, parent_b, rng)
    child_b = ordered_crossover(parent_b, parent_a, rng)
    return (
        swap_mutation(child_a, mutation_rate, rng),
        swap_mutation(child_b, mutation_rate, rng),
    )


def reproduce_population(
    population: Sequence[Route],
    mutation_rate: float,
    rng: random.Random,
) -> tuple[list[Route], int]:
    parents = [route[:] for route in population]
    rng.shuffle(parents)
    children: list[Route] = []

    for index in range(0, len(parents) - 1, 2):
        children.extend(create_children(parents[index], parents[index + 1], mutation_rate, rng))

    if len(parents) % 2:
        last_parent = parents[-1]
        partner = rng.choice(parents[:-1])
        children.extend(create_children(last_parent, partner, mutation_rate, rng))

    return [route[:] for route in population] + children, (len(parents) + 1) // 2


def _balanced_batches(population: Sequence[Route], batch_count: int) -> list[list[Route]]:
    return [
        [route[:] for route in population[index::batch_count]]
        for index in range(batch_count)
    ]


def _proportional_quotas(batch_sizes: Sequence[int], target_size: int) -> list[int]:
    quotas = [1] * len(batch_sizes)
    remaining = target_size - len(batch_sizes)
    capacities = [batch_size - 1 for batch_size in batch_sizes]
    total_capacity = sum(capacities)
    if remaining == 0:
        return quotas

    raw_additions = [remaining * capacity / total_capacity for capacity in capacities]
    additions = [floor(raw_addition) for raw_addition in raw_additions]
    quotas = [quota + addition for quota, addition in zip(quotas, additions)]
    remaining -= sum(additions)
    remainder_order = sorted(
        range(len(batch_sizes)),
        key=lambda index: (raw_additions[index] - additions[index], capacities[index]),
        reverse=True,
    )

    for index in remainder_order[:remaining]:
        quotas[index] += 1

    return quotas


def batch_survivor_cut(
    population: Sequence[Route],
    distances: Sequence[Sequence[float]],
    target_size: int,
    batch_count: int,
    rng: random.Random,
) -> tuple[list[Route], int, int]:
    if len(population) <= target_size:
        return [route[:] for route in population], 0, 0

    shuffled = [route[:] for route in population]
    rng.shuffle(shuffled)
    batches = _balanced_batches(shuffled, batch_count)
    quotas = _proportional_quotas([len(batch) for batch in batches], target_size)
    survivors: list[Route] = []

    for batch, quota in zip(batches, quotas):
        champion = min(batch, key=lambda route: route_distance(route, distances))
        remaining = [route for route in batch if route is not champion]
        survivors.append(champion[:])
        survivors.extend(route[:] for route in rng.sample(remaining, quota - 1))

    return survivors, len(population) - target_size, len(batches)


def _generation_stats(
    generation: int,
    route_distances: Sequence[float],
    global_best_distance: float,
    diversity: float,
    unique_routes: int,
    stagnation_count: int,
    parent_count: int,
    couple_count: int,
    child_count: int,
    population_size: int,
    pre_cut_population_size: int,
    survivor_batches: int,
    protected_count: int,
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
        parent_count=parent_count,
        couple_count=couple_count,
        child_count=child_count,
        population_size=population_size,
        pre_cut_population_size=pre_cut_population_size,
        survivor_batches=survivor_batches,
        protected_count=protected_count,
        cut_count=cut_count,
        population_round=population_round,
    )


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
    effective_population_limit = config.effective_population_limit
    parent_count = len(population)
    couple_count = 0
    child_count = 0
    pre_cut_population_size = len(population)
    batches_used = 0
    protected_count = 0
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
                len({canonical_route(route) for route in population}),
                stagnation_count,
                parent_count,
                couple_count,
                child_count,
                len(population),
                pre_cut_population_size,
                batches_used,
                protected_count,
                cut_count,
                generation,
            )
        )

        if generation == config.generations:
            break
        if config.early_stop_rounds is not None and stagnation_count >= config.early_stop_rounds:
            break

        parent_count = len(population)
        candidates, couple_count = reproduce_population(population, config.mutation_rate, rng)
        child_count = len(candidates) - parent_count
        pre_cut_population_size = len(candidates)
        population, cut_count, batches_used = batch_survivor_cut(
            candidates,
            distances,
            effective_population_limit,
            config.survivor_batches,
            rng,
        )
        protected_count = batches_used
        distances_by_route = _population_distances(population, distances)

    return GeneticAlgorithmResult(
        best_route=best_route,
        best_distance=best_distance,
        history=history,
        config=config,
        cities=list(cities),
    )
