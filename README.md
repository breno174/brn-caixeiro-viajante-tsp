# Algoritmo Genetico para TSP

Projeto Python para estudar Algoritmos Geneticos aplicados ao Problema do Caixeiro Viajante (TSP).

O foco do projeto e ser auditavel: cada execucao salva os dados usados, os parametros, o historico por geracao, a melhor rota encontrada, graficos para analise e um mapa interativo em HTML com `folium`.

O `folium` e usado para visualizar a rota em mapa. Os dados das cidades ficam em CSV local para auditoria, pois `folium` nao e uma fonte de dados de cidades.

## Preparacao

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -e .
```

## Executar um experimento

```powershell
python -m alg_genetic.cli run --seed 42 --population-size 120 --generations 400 --mutation-rate 0.06
```

Por padrao, o experimento usa `data/brazil_cities_35.csv`, com 35 cidades brasileiras e distancia geografica em km pela formula de haversine. Os resultados sao salvos em `results/<run_id>/`.

Use `--population-limit` para deixar a geracao criar candidatos ate um limite e depois cortar aleatoriamente de volta para `--population-size`:

```powershell
python -m alg_genetic.cli run --seed 42 --population-size 120 --population-limit 180
```

Use `--early-stop-rounds` para encerrar a execucao quando o melhor global ficar muitas geracoes sem melhorar:

```powershell
python -m alg_genetic.cli run --seed 42 --early-stop-rounds 50
```

Arquivos gerados:

- `config.json`: parametros da execucao.
- `cities.csv`: cidades usadas no experimento.
- `history.csv`: metricas por geracao, incluindo diversidade, rotas unicas, estagnacao, tamanho da populacao, tamanho antes do corte, quantidade cortada e rodada acumulada.
- `best_route.csv`: ordem final da melhor rota.
- `summary.json`: resumo da melhor solucao.
- `convergence.png`: evolucao da distancia ao longo das geracoes.
- `population_evolution.png`: evolucao da populacao por geracao, com melhor, media e pior individuo.
- `population_rounds.png`: total de individuos por rodada, antes e depois do corte aleatorio.
- `diversity.png`: diversidade genetica e quantidade de rotas unicas por geracao.
- `stagnation.png`: geracoes consecutivas sem melhora do melhor global.
- `best_route.png`: desenho da rota final.
- `best_route_map.html`: mapa interativo com a rota no Folium.

## Usar um arquivo de cidades

Crie um CSV com as colunas `id`, `name`, `x` e `y`. Para cidades reais, use `x=longitude` e `y=latitude`:

```csv
id,name,x,y
0,Sao Paulo,-46.6333,-23.5505
1,Rio de Janeiro,-43.1729,-22.9068
2,Brasilia,-47.8825,-15.7939
```

Depois execute:

```powershell
python -m alg_genetic.cli run --input data/cities.csv --seed 42
```

O CLI exige pelo menos 35 cidades para manter o escopo do problema.

## Usar cidades aleatorias

```powershell
python -m alg_genetic.cli run --random-cities --cities 35 --distance-metric euclidean --seed 42
```

## Testes

```powershell
python -m unittest discover -s tests
```
