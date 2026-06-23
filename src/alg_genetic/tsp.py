from __future__ import annotations

import math
import random
from collections.abc import Sequence

from alg_genetic.models import City

Route = list[int]


def generate_random_cities(count: int, rng: random.Random, max_coordinate: int = 100) -> list[City]:
    if count < 3:
        raise ValueError("O TSP precisa de pelo menos 3 cidades.")
    return [
        City(
            id=city_id,
            x=rng.uniform(0, max_coordinate),
            y=rng.uniform(0, max_coordinate),
            name=f"Cidade {city_id}",
        )
        for city_id in range(count)
    ]


def euclidean_distance(city_a: City, city_b: City) -> float:
    return math.hypot(city_b.x - city_a.x, city_b.y - city_a.y)


def haversine_distance(city_a: City, city_b: City) -> float:
    radius_km = 6371.0088
    lat_a = math.radians(city_a.y)
    lat_b = math.radians(city_b.y)
    delta_lat = math.radians(city_b.y - city_a.y)
    delta_lon = math.radians(city_b.x - city_a.x)

    a = (
        math.sin(delta_lat / 2) ** 2
        + math.cos(lat_a) * math.cos(lat_b) * math.sin(delta_lon / 2) ** 2
    )
    return 2 * radius_km * math.asin(math.sqrt(a))


def distance_matrix(cities: Sequence[City], metric: str = "euclidean") -> list[list[float]]:
    if metric == "euclidean":
        distance_fn = euclidean_distance
    elif metric == "haversine":
        distance_fn = haversine_distance
    else:
        raise ValueError("metric deve ser 'euclidean' ou 'haversine'.")
    return [[distance_fn(city_a, city_b) for city_b in cities] for city_a in cities]


def validate_route(route: Sequence[int], city_count: int) -> None:
    expected = set(range(city_count))
    actual = set(route)
    if len(route) != city_count or actual != expected:
        raise ValueError("Rota invalida: deve conter cada cidade exatamente uma vez.")


def route_distance(route: Sequence[int], distances: Sequence[Sequence[float]]) -> float:
    city_count = len(distances)
    validate_route(route, city_count)
    return sum(distances[route[index]][route[(index + 1) % city_count]] for index in range(city_count))


def create_individual(city_count: int, rng: random.Random) -> Route:
    route = list(range(city_count))
    rng.shuffle(route)
    return route


def create_population(city_count: int, population_size: int, rng: random.Random) -> list[Route]:
    return [create_individual(city_count, rng) for _ in range(population_size)]
