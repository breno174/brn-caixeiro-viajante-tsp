import random
import unittest

from alg_genetic.ga import ordered_crossover, route_diversity, run_genetic_algorithm, swap_mutation
from alg_genetic.models import City, GAConfig
from alg_genetic.tsp import distance_matrix, haversine_distance, route_distance, validate_route


class GeneticAlgorithmTests(unittest.TestCase):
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

    def test_route_diversity_uses_average_position_difference(self):
        population = [
            [0, 1, 2],
            [0, 1, 2],
            [2, 1, 0],
        ]

        self.assertAlmostEqual(route_diversity(population), 4 / 9)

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

    def test_population_limit_records_random_cut_metrics(self):
        cities = [
            City(0, 0, 0),
            City(1, 0, 1),
            City(2, 1, 1),
            City(3, 1, 0),
            City(4, 0.5, 0.5),
        ]
        config = GAConfig(population_size=10, population_limit=15, generations=3, seed=123)

        result = run_genetic_algorithm(cities, config)

        self.assertEqual([stats.population_round for stats in result.history], [0, 1, 2, 3])
        self.assertEqual(result.history[0].population_size, 10)
        self.assertEqual(result.history[0].pre_cut_population_size, 10)
        self.assertEqual(result.history[0].cut_count, 0)
        for stats in result.history[1:]:
            self.assertEqual(stats.population_size, 10)
            self.assertEqual(stats.pre_cut_population_size, 15)
            self.assertEqual(stats.cut_count, 5)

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


if __name__ == "__main__":
    unittest.main()
