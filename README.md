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

Por padrao, o experimento usa `data/brazil_cities.csv`, criado a partir da segunda aba (`UTP`) da planilha `APENDICE_VII__DADOS_DE_MUNICÍPIOS_E_UTP_PAN24.xlsx`. O arquivo contem as sedes encontradas em `NOME_SEDE`, com latitude e longitude das colunas E e F. Os resultados sao salvos em `results/<run_id>/`.

O CSV consolidado possui 771 sedes e tambem preserva UF, codigo IBGE e identificador UTP para auditoria. A primeira e a terceira aba da planilha nao participam dessa importacao.

`--population-size` define a populacao inicial. Os primeiros individuos sao criados aleatoriamente: para cada individuo, a ordem das cidades e embaralhada para formar uma rota valida. Quando `--seed` e informado, esse sorteio pode ser reproduzido.

Pais e filhos permanecem juntos, e cada casal gera dois descendentes. Quando `--population-limit` nao e informado, o limite padrao e duas vezes a populacao inicial. Assim, uma populacao inicial de 80 individuos cresce ate o limite de 160.

```powershell
python -m alg_genetic.cli run --seed 42 --population-size 80 --population-limit 160 --survivor-batches 8
```

Ao ultrapassar o limite, os candidatos sao divididos em batches. O melhor individuo de cada batch e preservado e as demais vagas sao preenchidas aleatoriamente dentro do grupo.

Use `--early-stop-rounds` para encerrar a execucao quando o melhor global ficar muitas geracoes sem melhorar:

```powershell
python -m alg_genetic.cli run --seed 42 --early-stop-rounds 50
```

Arquivos gerados:

- `config.json`: parametros da execucao.
- `cities.csv`: cidades usadas no experimento.
- `history.csv`: metricas de distancia, diversidade, pais, casais, filhos, batches, individuos protegidos e cortes por geracao.
- `best_route.csv`: ordem final da melhor rota.
- `best_route_steps.csv`: origem, destino, distancia e distancia acumulada de cada passo.
- `summary.json`: resumo da melhor solucao.
- `convergence.png`: evolucao da distancia ao longo das geracoes.
- `population_evolution.png`: evolucao da populacao por geracao, com melhor, media e pior individuo.
- `population_rounds.png`: pais, filhos e totais antes e depois do corte por rodada.
- `diversity.png`: diversidade genetica e quantidade de rotas unicas por geracao.
- `stagnation.png`: geracoes consecutivas sem melhora do melhor global.
- `best_route.png`: desenho da rota final.
- `best_route_sequence.png`: ordem de visita com setas, inicio e retorno ao ponto inicial.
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

O CLI exige pelo menos 75 cidades para manter o escopo do problema.

## Usar cidades aleatorias

`--random-cities` sorteia cidades reais do CSV padrao. A mesma `--seed` produz o mesmo conjunto e a mesma ordem inicial:

```powershell
python -m alg_genetic.cli run --random-cities --cities 75 --distance-metric euclidean --seed 42
```

Como as coordenadas sao longitude e latitude, use `--distance-metric haversine` quando quiser distancias geograficas em quilometros. Com `euclidean`, a distancia e calculada diretamente em graus.

## Testes

```powershell
python -m unittest discover -s tests
```
