from __future__ import annotations

import os
from pathlib import Path

from alg_genetic.ga import GeneticAlgorithmResult


def _configure_headless_matplotlib(output_path: Path) -> None:
    cache_dir = output_path.parent / ".matplotlib-cache"
    cache_dir.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("MPLBACKEND", "Agg")
    os.environ.setdefault("MPLCONFIGDIR", str(cache_dir))


def plot_convergence(result: GeneticAlgorithmResult, output_path: Path) -> None:
    _configure_headless_matplotlib(output_path)
    import matplotlib.pyplot as plt

    output_path.parent.mkdir(parents=True, exist_ok=True)
    generations = [stats.generation for stats in result.history]
    best = [stats.best_distance for stats in result.history]
    mean = [stats.mean_distance for stats in result.history]
    global_best = [stats.global_best_distance for stats in result.history]

    plt.figure(figsize=(10, 6))
    plt.plot(generations, mean, label="Media da geracao", linewidth=1.8, color="#2ca02c", alpha=0.8)
    plt.plot(generations, best, label="Melhor da geracao", linewidth=1.8, color="#1f77b4", alpha=0.75)
    plt.step(
        generations,
        global_best,
        where="post",
        label="Melhor global",
        linewidth=2.2,
        linestyle="--",
        color="#111111",
    )
    plt.xlabel("Geracao")
    plt.ylabel("Distancia total")
    plt.title("Convergencia do algoritmo genetico")
    plt.legend()
    plt.grid(alpha=0.25)
    plt.tight_layout()
    plt.savefig(output_path, dpi=140)
    plt.close()


def plot_population_evolution(result: GeneticAlgorithmResult, output_path: Path) -> None:
    _configure_headless_matplotlib(output_path)
    import matplotlib.pyplot as plt

    output_path.parent.mkdir(parents=True, exist_ok=True)
    generations = [stats.generation for stats in result.history]
    best = [stats.best_distance for stats in result.history]
    mean = [stats.mean_distance for stats in result.history]
    worst = [stats.worst_distance for stats in result.history]

    plt.figure(figsize=(10, 6))
    plt.fill_between(
        generations,
        best,
        worst,
        color="#b8c7d9",
        alpha=0.35,
        label="Faixa da populacao",
    )
    plt.plot(generations, best, label="Melhor individuo", linewidth=1.8, color="#1f77b4")
    plt.plot(generations, mean, label="Media da populacao", linewidth=1.8, color="#2ca02c")
    plt.plot(generations, worst, label="Pior individuo", linewidth=1.2, color="#d62728", alpha=0.75)
    plt.xlabel("Geracao")
    plt.ylabel("Distancia total")
    plt.title("Evolucao da populacao ao longo das geracoes")
    plt.legend()
    plt.grid(alpha=0.25)
    plt.tight_layout()
    plt.savefig(output_path, dpi=140)
    plt.close()


def plot_population_rounds(result: GeneticAlgorithmResult, output_path: Path) -> None:
    _configure_headless_matplotlib(output_path)
    import matplotlib.pyplot as plt

    output_path.parent.mkdir(parents=True, exist_ok=True)
    rounds = [stats.population_round for stats in result.history]
    parent_counts = [stats.parent_count for stats in result.history]
    child_counts = [stats.child_count for stats in result.history]
    pre_cut_sizes = [stats.pre_cut_population_size for stats in result.history]
    population_sizes = [stats.population_size for stats in result.history]

    plt.figure(figsize=(10, 6))
    plt.plot(
        rounds,
        parent_counts,
        linewidth=1.8,
        label="Pais",
        color="#1f77b4",
    )
    plt.plot(
        rounds,
        child_counts,
        linewidth=1.8,
        label="Filhos gerados",
        color="#2ca02c",
    )
    plt.plot(
        rounds,
        pre_cut_sizes,
        linewidth=2.2,
        label="Total antes do corte",
        color="#9467bd",
    )
    plt.plot(
        rounds,
        population_sizes,
        linewidth=2.2,
        linestyle="--",
        label="Total depois do corte",
        color="#d62728",
    )
    plt.fill_between(rounds, population_sizes, pre_cut_sizes, color="#9467bd", alpha=0.15)
    plt.xlabel("Rodada / nova populacao")
    plt.ylabel("Total de individuos")
    plt.title("Crescimento e corte da populacao por rodada")
    plt.legend()
    plt.grid(alpha=0.25)
    plt.tight_layout()
    plt.savefig(output_path, dpi=140)
    plt.close()


def plot_diversity(result: GeneticAlgorithmResult, output_path: Path) -> None:
    _configure_headless_matplotlib(output_path)
    import matplotlib.pyplot as plt

    output_path.parent.mkdir(parents=True, exist_ok=True)
    generations = [stats.generation for stats in result.history]
    diversity = [stats.diversity for stats in result.history]
    unique_routes = [stats.unique_routes for stats in result.history]

    figure, first_axis = plt.subplots(figsize=(10, 5))
    first_axis.plot(generations, diversity, linewidth=2.0, color="#17becf", label="Diversidade")
    first_axis.set_xlabel("Geracao")
    first_axis.set_ylabel("Diversidade media")
    first_axis.set_ylim(0, 1)
    first_axis.grid(alpha=0.25)

    second_axis = first_axis.twinx()
    second_axis.plot(
        generations,
        unique_routes,
        linewidth=1.7,
        color="#7f7f7f",
        linestyle="--",
        label="Rotas unicas",
    )
    second_axis.set_ylabel("Rotas unicas")

    lines = first_axis.get_lines() + second_axis.get_lines()
    labels = [line.get_label() for line in lines]
    first_axis.legend(lines, labels, loc="best")
    figure.suptitle("Diversidade genetica da populacao")
    figure.tight_layout()
    figure.savefig(output_path, dpi=140)
    plt.close(figure)


def plot_stagnation(result: GeneticAlgorithmResult, output_path: Path) -> None:
    _configure_headless_matplotlib(output_path)
    import matplotlib.pyplot as plt

    output_path.parent.mkdir(parents=True, exist_ok=True)
    generations = [stats.generation for stats in result.history]
    stagnation = [stats.stagnation_count for stats in result.history]

    plt.figure(figsize=(10, 5))
    plt.step(generations, stagnation, where="post", linewidth=2.0, color="#ff7f0e")
    plt.xlabel("Geracao")
    plt.ylabel("Geracoes sem melhora")
    plt.title("Estagnacao do melhor global")
    plt.grid(alpha=0.25)
    plt.tight_layout()
    plt.savefig(output_path, dpi=140)
    plt.close()


def plot_best_route(result: GeneticAlgorithmResult, output_path: Path) -> None:
    _configure_headless_matplotlib(output_path)
    import matplotlib.pyplot as plt

    output_path.parent.mkdir(parents=True, exist_ok=True)
    ordered_cities = [result.cities[index] for index in result.best_route]
    ordered_cities.append(ordered_cities[0])
    x_values = [city.x for city in ordered_cities]
    y_values = [city.y for city in ordered_cities]

    plt.figure(figsize=(8, 8))
    plt.plot(x_values, y_values, marker="o", linewidth=1.6)
    for city in result.cities:
        plt.text(city.x, city.y, str(city.id), fontsize=8, ha="right", va="bottom")
    plt.xlabel("X / Longitude")
    plt.ylabel("Y / Latitude")
    plt.title(f"Melhor rota encontrada: {result.best_distance:.2f}")
    plt.grid(alpha=0.25)
    plt.tight_layout()
    plt.savefig(output_path, dpi=140)
    plt.close()


def plot_best_route_sequence(result: GeneticAlgorithmResult, output_path: Path) -> None:
    _configure_headless_matplotlib(output_path)
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D

    output_path.parent.mkdir(parents=True, exist_ok=True)
    route_cities = [result.cities[index] for index in result.best_route]
    figure, axis = plt.subplots(figsize=(10, 10))

    for step, origin in enumerate(route_cities):
        destination = route_cities[(step + 1) % len(route_cities)]
        is_return = step == len(route_cities) - 1
        axis.annotate(
            "",
            xy=(destination.x, destination.y),
            xytext=(origin.x, origin.y),
            arrowprops={
                "arrowstyle": "->",
                "color": "#d62728" if is_return else "#1f77b4",
                "linewidth": 1.5,
                "alpha": 0.8,
                "shrinkA": 5,
                "shrinkB": 5,
            },
        )

    x_values = [city.x for city in route_cities]
    y_values = [city.y for city in route_cities]
    axis.scatter(x_values[1:], y_values[1:], s=42, color="#1f77b4", zorder=3)
    axis.scatter([x_values[0]], [y_values[0]], s=90, color="#2ca02c", zorder=4)

    for order, city in enumerate(route_cities, start=1):
        axis.annotate(
            f"{order} (ID {city.id})",
            (city.x, city.y),
            xytext=(4, 5),
            textcoords="offset points",
            fontsize=8,
        )

    axis.set_xlabel("X / Longitude")
    axis.set_ylabel("Y / Latitude")
    axis.set_title(f"Sequencia da melhor rota: {result.best_distance:.2f}")
    axis.grid(alpha=0.25)
    axis.legend(
        handles=[
            Line2D([0], [0], marker="o", color="none", markerfacecolor="#2ca02c", label="Inicio"),
            Line2D([0], [0], color="#1f77b4", label="Passos da rota"),
            Line2D([0], [0], color="#d62728", label="Retorno ao inicio"),
        ]
    )
    figure.tight_layout()
    figure.savefig(output_path, dpi=140)
    plt.close(figure)


def write_folium_route_map(result: GeneticAlgorithmResult, output_path: Path) -> Path:
    import folium

    output_path.parent.mkdir(parents=True, exist_ok=True)
    route_cities = [result.cities[index] for index in result.best_route]
    route_coordinates = [(city.y, city.x) for city in route_cities]
    route_coordinates.append(route_coordinates[0])

    center = [
        sum(city.y for city in result.cities) / len(result.cities),
        sum(city.x for city in result.cities) / len(result.cities),
    ]
    route_map = folium.Map(location=center, zoom_start=4, tiles="OpenStreetMap", control_scale=True)
    folium.PolyLine(
        route_coordinates,
        color="blue",
        weight=3,
        opacity=0.85,
        tooltip=f"Melhor rota: {result.best_distance:.2f}",
    ).add_to(route_map)

    for order, city in enumerate(route_cities):
        label = city.display_name or f"Cidade {city.id}"
        folium.Marker(
            location=(city.y, city.x),
            tooltip=f"{order + 1}. {label}",
            popup=f"{order + 1}. {label}<br>ID: {city.id}<br>lon: {city.x}<br>lat: {city.y}",
        ).add_to(route_map)

    route_map.fit_bounds(route_coordinates)
    route_map.save(str(output_path))
    return output_path


def write_plots(result: GeneticAlgorithmResult, output_dir: Path) -> list[Path]:
    paths = [
        output_dir / "convergence.png",
        output_dir / "population_evolution.png",
        output_dir / "population_rounds.png",
        output_dir / "diversity.png",
        output_dir / "stagnation.png",
        output_dir / "best_route.png",
        output_dir / "best_route_sequence.png",
    ]
    plot_convergence(result, paths[0])
    plot_population_evolution(result, paths[1])
    plot_population_rounds(result, paths[2])
    plot_diversity(result, paths[3])
    plot_stagnation(result, paths[4])
    plot_best_route(result, paths[5])
    plot_best_route_sequence(result, paths[6])
    return paths
