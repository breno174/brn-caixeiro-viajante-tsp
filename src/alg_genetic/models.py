from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class City:
    id: int
    x: float
    y: float
    name: str = ""
    uf: str = ""
    ibge_code: int | None = None

    @property
    def display_name(self) -> str:
        return f"{self.name} - {self.uf}" if self.uf else self.name


@dataclass(frozen=True)
class GAConfig:
    population_size: int = 80
    population_limit: int | None = None
    survivor_batches: int = 8
    generations: int = 250
    early_stop_rounds: int | None = None
    mutation_rate: float = 0.05
    seed: int | None = None
    distance_metric: str = "euclidean"

    @property
    def effective_population_limit(self) -> int:
        return self.population_limit or self.population_size * 2

    def validate(self) -> None:
        if self.population_size < 2:
            raise ValueError("population_size deve ser pelo menos 2.")
        if self.population_limit is not None and self.population_limit < self.population_size:
            raise ValueError("population_limit deve ser maior ou igual a population_size.")
        if self.survivor_batches < 1:
            raise ValueError("survivor_batches deve ser pelo menos 1.")
        if self.effective_population_limit < self.survivor_batches:
            raise ValueError("O limite efetivo da populacao deve ser maior ou igual a survivor_batches.")
        if self.generations < 1:
            raise ValueError("generations deve ser pelo menos 1.")
        if self.early_stop_rounds is not None and self.early_stop_rounds < 1:
            raise ValueError("early_stop_rounds deve ser pelo menos 1.")
        if not 0 <= self.mutation_rate <= 1:
            raise ValueError("mutation_rate deve estar entre 0 e 1.")
        if self.distance_metric not in {"euclidean", "haversine"}:
            raise ValueError("distance_metric deve ser 'euclidean' ou 'haversine'.")

    def to_dict(self) -> dict[str, int | float | str | None]:
        return {**asdict(self), "effective_population_limit": self.effective_population_limit}
