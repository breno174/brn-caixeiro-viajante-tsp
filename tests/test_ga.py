import csv
import random
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from alg_genetic.ga import (
    _balanced_batches,
    batch_survivor_cut,
    canonical_route,
    create_children,
    ordered_crossover,
    reproduce_population,
    route_diversity,
    run_genetic_algorithm,
    swap_mutation,
)
from alg_genetic.io import save_run_artifacts
from alg_genetic.models import City, GAConfig
from alg_genetic.plotting import write_plots
from alg_genetic.tsp import (
    create_population,
    distance_matrix,
    haversine_distance,
    route_distance,
    sample_cities,
    validate_route,
)


class GeneticAlgorithmTests(unittest.TestCase):
    def test_initial_population_is_random_and_reproducible_by_seed(self):
        first_population = create_population(6, 8, random.Random(42))
        repeated_population = create_population(6, 8, random.Random(42))
        different_population = create_population(6, 8, random.Random(43))

        self.assertEqual(first_population, repeated_population)
        self.assertNotEqual(first_population, different_population)
        for individual in first_population:
            validate_route(individual, 6)

    def test_real_cities_are_sampled_without_replacement_by_seed(self):
        cities = [City(index, index, index, f"Cidade {index}") for index in range(100)]

        first_sample = sample_cities(cities, 75, random.Random(42))
        repeated_sample = sample_cities(cities, 75, random.Random(42))

        self.assertEqual(first_sample, repeated_sample)
        self.assertEqual(len(first_sample), 75)
        self.assertEqual(len({city.id for city in first_sample}), 75)

    def test_ordered_crossover_preserves_valid_permutation(self):
        rng = random.Random(7)
        parent_a = [0, 1, 2, 3, 4, 5]
        parent_b = [3, 5, 1, 0, 4, 2]

        child = ordered_crossover(parent_a, parent_b, rng)

        self.assertEqual(sorted(child), parent_a)
        validate_route(child, len(parent_a))

    def test_swap_mutation_preserves_valid_permutation(self):
        rng = random.Random(1)
        route = [0, 1, 2, 3, 4]

        mutated = swap_mutation(route, mutation_rate=1.0, rng=rng)

        self.assertEqual(sorted(mutated), route)
        validate_route(mutated, len(route))

    def test_couple_produces_two_valid_children(self):
        rng = random.Random(7)
        parent_a = [0, 1, 2, 3, 4, 5]
        parent_b = [3, 5, 1, 0, 4, 2]

        child_a, child_b = create_children(parent_a, parent_b, mutation_rate=0, rng=rng)

        validate_route(child_a, len(parent_a))
        validate_route(child_b, len(parent_a))
        self.assertNotEqual(child_a, child_b)

    def test_mutation_is_applied_independently_to_each_child(self):
        rng = random.Random(7)
        parent_a = [0, 1, 2, 3, 4, 5]
        parent_b = [3, 5, 1, 0, 4, 2]

        with patch("alg_genetic.ga.swap_mutation", wraps=swap_mutation) as mutation:
            children = create_children(parent_a, parent_b, mutation_rate=1, rng=rng)

        self.assertEqual(mutation.call_count, 2)
        self.assertIsNot(mutation.call_args_list[0].args[0], mutation.call_args_list[1].args[0])
        for child in children:
            validate_route(child, len(parent_a))

    def test_odd_population_uses_an_extra_random_partner(self):
        population = [
            [0, 1, 2, 3],
            [0, 1, 3, 2],
            [0, 2, 1, 3],
            [0, 2, 3, 1],
            [0, 3, 1, 2],
        ]

        candidates, couple_count = reproduce_population(population, mutation_rate=0, rng=random.Random(3))

        self.assertEqual(couple_count, 3)
        self.assertEqual(len(candidates), 11)

    def test_route_diversity_uses_undirected_tsp_edges(self):
        population = [
            [0, 1, 2, 3],
            [2, 3, 0, 1],
            [3, 2, 1, 0],
        ]

        self.assertEqual(route_diversity(population), 0)
        self.assertEqual(canonical_route(population[0]), canonical_route(population[1]))
        self.assertEqual(canonical_route(population[0]), canonical_route(population[2]))
        self.assertGreater(route_diversity([population[0], [0, 1, 3, 2]]), 0)

    def test_genetic_algorithm_returns_valid_route_and_history(self):
        cities = [
            City(0, 0, 0),
            City(1, 0, 1),
            City(2, 1, 1),
            City(3, 1, 0),
            City(4, 0.5, 0.5),
        ]
        config = GAConfig(population_size=20, generations=30, mutation_rate=0.1, seed=123)

        result = run_genetic_algorithm(cities, config)

        validate_route(result.best_route, len(cities))
        self.assertEqual(len(result.history), config.generations + 1)
        self.assertGreater(result.best_distance, 0)
        self.assertAlmostEqual(result.best_distance, route_distance(result.best_route, distance_matrix(cities)))

        global_best = [stats.global_best_distance for stats in result.history]
        self.assertEqual(global_best, sorted(global_best, reverse=True))
        self.assertTrue(all(0 <= stats.diversity <= 1 for stats in result.history))
        self.assertTrue(all(stats.unique_routes >= 1 for stats in result.history))
        self.assertEqual(result.history[0].stagnation_count, 0)

    def test_population_grows_to_default_two_times_limit(self):
        cities = [
            City(0, 0, 0),
            City(1, 0, 1),
            City(2, 1, 1),
            City(3, 1, 0),
            City(4, 0.5, 0.5),
        ]
        config = GAConfig(population_size=80, generations=3, seed=123)

        result = run_genetic_algorithm(cities, config)

        self.assertEqual([stats.population_size for stats in result.history], [80, 160, 160, 160])
        self.assertEqual([stats.parent_count for stats in result.history], [80, 80, 160, 160])
        self.assertEqual([stats.child_count for stats in result.history], [0, 80, 160, 160])
        self.assertEqual([stats.pre_cut_population_size for stats in result.history], [80, 160, 320, 320])
        self.assertEqual([stats.cut_count for stats in result.history], [0, 0, 160, 160])
        self.assertEqual(result.history[-1].survivor_batches, 8)
        self.assertEqual(result.history[-1].protected_count, 8)

    def test_non_divisible_limit_is_cut_exactly(self):
        cities = [
            City(0, 0, 0),
            City(1, 0, 1),
            City(2, 1, 1),
            City(3, 1, 0),
            City(4, 0.5, 0.5),
        ]
        config = GAConfig(
            population_size=10,
            population_limit=17,
            survivor_batches=8,
            generations=2,
            seed=123,
        )

        result = run_genetic_algorithm(cities, config)

        self.assertEqual([stats.population_size for stats in result.history], [10, 17, 17])
        self.assertEqual([stats.pre_cut_population_size for stats in result.history], [10, 20, 35])
        self.assertEqual([stats.cut_count for stats in result.history], [0, 3, 18])

    def test_batch_cut_preserves_each_local_champion(self):
        cities = [
            City(0, 0, 0),
            City(1, 0, 1),
            City(2, 1, 1),
            City(3, 1, 0),
            City(4, 0.5, 0.5),
        ]
        distances = distance_matrix(cities)
        population = []
        source_rng = random.Random(9)
        while len(population) < 30:
            route = list(range(len(cities)))
            source_rng.shuffle(route)
            if route not in population:
                population.append(route)

        expected_order = [route[:] for route in population]
        random.Random(14).shuffle(expected_order)
        batches = _balanced_batches(expected_order, 8)
        champions = [
            min(batch, key=lambda route: route_distance(route, distances))
            for batch in batches
        ]

        survivors, removed, protected = batch_survivor_cut(
            population,
            distances,
            target_size=17,
            batch_count=8,
            rng=random.Random(14),
        )

        survivor_routes = {tuple(route) for route in survivors}
        self.assertEqual(len(survivors), 17)
        self.assertEqual(removed, 13)
        self.assertEqual(protected, 8)
        self.assertTrue(all(tuple(champion) in survivor_routes for champion in champions))

        global_best = {
            tuple(route)
            for route in sorted(population, key=lambda route: route_distance(route, distances))[:17]
        }
        self.assertNotEqual(survivor_routes, global_best)

    def test_early_stop_rounds_stop_after_stagnation_limit(self):
        cities = [
            City(0, 0, 0),
            City(1, 0, 0),
            City(2, 0, 0),
        ]
        config = GAConfig(population_size=6, generations=20, early_stop_rounds=2, seed=123)

        result = run_genetic_algorithm(cities, config)

        self.assertEqual(result.history[-1].generation, 2)
        self.assertEqual(result.history[-1].stagnation_count, 2)

    def test_haversine_distance_uses_geographic_coordinates(self):
        origin = City(0, x=0, y=0, name="Origem")
        one_degree_east = City(1, x=1, y=0, name="Um grau leste")

        self.assertAlmostEqual(haversine_distance(origin, one_degree_east), 111.195, places=2)

    def test_run_artifacts_include_steps_and_all_plots(self):
        cities = [
            City(0, 0, 0, "A"),
            City(1, 0, 1, "B"),
            City(2, 1, 1, "C"),
            City(3, 1, 0, "D"),
            City(4, 0.5, 0.5, "E"),
        ]
        result = run_genetic_algorithm(
            cities,
            GAConfig(population_size=8, population_limit=16, survivor_batches=4, generations=2, seed=5),
        )

        with tempfile.TemporaryDirectory() as temporary_directory:
            output_dir = Path(temporary_directory)
            save_run_artifacts(output_dir, result, "test-run")
            plots = write_plots(result, output_dir)

            expected_files = {
                "config.json",
                "cities.csv",
                "history.csv",
                "best_route.csv",
                "best_route_steps.csv",
                "summary.json",
                "convergence.png",
                "population_evolution.png",
                "population_rounds.png",
                "diversity.png",
                "stagnation.png",
                "best_route.png",
                "best_route_sequence.png",
            }
            self.assertTrue(expected_files.issubset({path.name for path in output_dir.iterdir()}))
            self.assertTrue(all(path.exists() for path in plots))

            with (output_dir / "best_route_steps.csv").open(encoding="utf-8", newline="") as file:
                steps = list(csv.DictReader(file))

            self.assertEqual(len(steps), len(cities))
            self.assertEqual(steps[-1]["destination_city_id"], steps[0]["origin_city_id"])
            self.assertAlmostEqual(float(steps[-1]["cumulative_distance"]), result.best_distance)


if __name__ == "__main__":
    unittest.main()
