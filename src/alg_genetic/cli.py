from __future__ import annotations

import argparse
import random
from datetime import datetime
from pathlib import Path

from alg_genetic.ga import run_genetic_algorithm
from alg_genetic.io import config_from_args, read_cities_csv, save_run_artifacts
from alg_genetic.plotting import write_folium_route_map, write_plots
from alg_genetic.tsp import sample_cities

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CITIES_PATH = PROJECT_ROOT / "data" / "brazil_cities.csv"
MIN_CITY_COUNT = 75


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="alg-genetic",
        description="Algoritmo genetico auditavel para TSP.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    run_parser = subparsers.add_parser("run", help="Executa um experimento de TSP.")
    run_parser.add_argument("--input", type=Path, help="CSV com colunas id, name, x e y.")
    run_parser.add_argument(
        "--random-cities",
        action="store_true",
        help="Sorteia cidades reais do CSV padrao.",
    )
    run_parser.add_argument("--cities", type=int, default=MIN_CITY_COUNT, help="Quantidade de cidades sorteadas.")
    run_parser.add_argument("--population-size", type=int, default=80)
    run_parser.add_argument(
        "--population-limit",
        type=int,
        help="Limite de individuos; por padrao usa duas vezes population-size.",
    )
    run_parser.add_argument("--survivor-batches", type=int, default=8)
    run_parser.add_argument("--generations", type=int, default=250)
    run_parser.add_argument(
        "--early-stop-rounds",
        type=int,
        help="Para antes de --generations se o melhor global nao melhorar por essa quantidade de geracoes.",
    )
    run_parser.add_argument("--mutation-rate", type=float, default=0.05)
    run_parser.add_argument("--distance-metric", choices=["euclidean", "haversine"], default="haversine")
    run_parser.add_argument("--seed", type=int)
    run_parser.add_argument("--output-dir", type=Path, default=Path("results"))
    run_parser.add_argument("--skip-plots", action="store_true", help="Nao gera arquivos PNG.")
    run_parser.add_argument("--skip-map", action="store_true", help="Nao gera mapa HTML com Folium.")

    return parser


def run_command(args: argparse.Namespace) -> int:
    config = config_from_args(args)
    rng = random.Random(config.seed)

    if args.input:
        cities = read_cities_csv(args.input)
    elif args.random_cities:
        available_cities = read_cities_csv(DEFAULT_CITIES_PATH)
        cities = sample_cities(available_cities, args.cities, rng)
    else:
        cities = read_cities_csv(DEFAULT_CITIES_PATH)

    if len(cities) < MIN_CITY_COUNT:
        raise ValueError(f"A execucao precisa de pelo menos {MIN_CITY_COUNT} cidades.")

    result = run_genetic_algorithm(cities, config)
    run_id = datetime.now().strftime("%Y%m%d-%H%M%S")
    output_dir = args.output_dir / run_id
    save_run_artifacts(output_dir, result, run_id)

    generated_plots: list[Path] = []
    if not args.skip_plots:
        try:
            generated_plots = write_plots(result, output_dir)
        except ImportError:
            print("matplotlib nao esta instalado; artefatos CSV/JSON foram salvos sem graficos.")

    generated_map: Path | None = None
    if not args.skip_map:
        try:
            generated_map = write_folium_route_map(result, output_dir / "best_route_map.html")
        except ImportError:
            print("folium nao esta instalado; mapa HTML nao foi gerado.")

    print(f"Run ID: {run_id}")
    print(f"Melhor distancia: {result.best_distance:.4f}")
    print(f"Melhor rota: {result.best_route}")
    print(f"Artefatos: {output_dir.resolve()}")
    for plot in generated_plots:
        print(f"Grafico: {plot.resolve()}")
    if generated_map:
        print(f"Mapa Folium: {generated_map.resolve()}")
    return 0


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    if args.command == "run":
        return run_command(args)
    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
