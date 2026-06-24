from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Sequence

from alg_genetic.ga import GeneticAlgorithmResult
from alg_genetic.models import City, GAConfig
from alg_genetic.tsp import distance_matrix


def read_cities_csv(path: Path) -> list[City]:
    with path.open("r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        required = {"id", "x", "y"}
        if not required.issubset(reader.fieldnames or set()):
            raise ValueError("CSV de cidades deve conter as colunas id, x e y.")
        return [
            City(
                id=int(row["id"]),
                x=float(row["x"]),
                y=float(row["y"]),
                name=row.get("name", ""),
                uf=row.get("uf", ""),
                ibge_code=int(row["ibge_code"]) if row.get("ibge_code") else None,
            )
            for row in reader
        ]


def write_cities_csv(path: Path, cities: Sequence[City]) -> None:
    _ensure_parent(path)
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=["id", "name", "uf", "ibge_code", "x", "y"])
        writer.writeheader()
        for city in cities:
            writer.writerow(
                {
                    "id": city.id,
                    "name": city.name,
                    "uf": city.uf,
                    "ibge_code": city.ibge_code,
                    "x": city.x,
                    "y": city.y,
                }
            )


def write_history_csv(path: Path, result: GeneticAlgorithmResult) -> None:
    _ensure_parent(path)
    rows = [stats.to_row() for stats in result.history]
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def write_best_route_csv(path: Path, result: GeneticAlgorithmResult) -> None:
    _ensure_parent(path)
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=["order", "city_id", "name", "uf", "ibge_code", "x", "y"])
        writer.writeheader()
        for order, city_index in enumerate(result.best_route):
            city = result.cities[city_index]
            writer.writerow(
                {
                    "order": order,
                    "city_id": city.id,
                    "name": city.name,
                    "uf": city.uf,
                    "ibge_code": city.ibge_code,
                    "x": city.x,
                    "y": city.y,
                }
            )


def write_best_route_steps_csv(path: Path, result: GeneticAlgorithmResult) -> None:
    _ensure_parent(path)
    distances = distance_matrix(result.cities, metric=result.config.distance_metric)
    cumulative_distance = 0.0
    fields = [
        "step",
        "origin_city_id",
        "origin_name",
        "origin_uf",
        "destination_city_id",
        "destination_name",
        "destination_uf",
        "step_distance",
        "cumulative_distance",
    ]

    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        for step, origin_index in enumerate(result.best_route, start=1):
            destination_index = result.best_route[step % len(result.best_route)]
            origin = result.cities[origin_index]
            destination = result.cities[destination_index]
            step_distance = distances[origin_index][destination_index]
            cumulative_distance += step_distance
            writer.writerow(
                {
                    "step": step,
                    "origin_city_id": origin.id,
                    "origin_name": origin.name,
                    "origin_uf": origin.uf,
                    "destination_city_id": destination.id,
                    "destination_name": destination.name,
                    "destination_uf": destination.uf,
                    "step_distance": step_distance,
                    "cumulative_distance": cumulative_distance,
                }
            )


def write_json(path: Path, payload: dict) -> None:
    _ensure_parent(path)
    with path.open("w", encoding="utf-8") as file:
        json.dump(payload, file, indent=2, ensure_ascii=True)
        file.write("\n")


def save_run_artifacts(output_dir: Path, result: GeneticAlgorithmResult, run_id: str) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    write_json(output_dir / "config.json", {"run_id": run_id, **result.config.to_dict()})
    write_cities_csv(output_dir / "cities.csv", result.cities)
    write_history_csv(output_dir / "history.csv", result)
    write_best_route_csv(output_dir / "best_route.csv", result)
    write_best_route_steps_csv(output_dir / "best_route_steps.csv", result)
    write_json(
        output_dir / "summary.json",
        {
            "run_id": run_id,
            "best_distance": result.best_distance,
            "distance_metric": result.config.distance_metric,
            "best_route": result.best_route,
            "best_route_city_names": [result.cities[index].display_name for index in result.best_route],
            "closed_route": [*result.best_route, result.best_route[0]],
            "closed_route_city_names": [
                *[result.cities[index].display_name for index in result.best_route],
                result.cities[result.best_route[0]].display_name,
            ],
            "generations_recorded": len(result.history),
            "final_generation": result.history[-1].generation,
            "stopped_early": result.history[-1].generation < result.config.generations,
        },
    )


def config_from_args(args) -> GAConfig:
    return GAConfig(
        population_size=args.population_size,
        population_limit=args.population_limit,
        survivor_batches=args.survivor_batches,
        generations=args.generations,
        early_stop_rounds=args.early_stop_rounds,
        mutation_rate=args.mutation_rate,
        seed=args.seed,
        distance_metric=args.distance_metric,
    )


def _ensure_parent(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
