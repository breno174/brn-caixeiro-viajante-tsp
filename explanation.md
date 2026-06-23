# Explanation

## Metodologia usada

Este projeto aplica um Algoritmo Genetico ao Problema do Caixeiro Viajante (TSP). Cada individuo da populacao representa uma rota completa: uma permutacao dos indices das cidades. A qualidade de uma rota e medida pela distancia total do percurso fechado, ou seja, a rota passa por todas as cidades e retorna ao ponto inicial.

O experimento comeca criando uma populacao inicial aleatoria com `--population-size` individuos. Em cada geracao, o algoritmo calcula a distancia de todas as rotas, registra as metricas no `history.csv` e guarda separadamente a melhor rota global ja encontrada.

Para formar candidatos da proxima populacao, o algoritmo usa:

- Elitismo: copia os `--elite-size` melhores individuos da geracao atual para os candidatos.
- Selecao por torneio: escolhe alguns individuos aleatorios, definidos por `--tournament-size`, e usa o melhor entre eles como pai.
- Cruzamento ordenado: combina dois pais preservando uma rota valida, sem repetir cidades e sem perder cidades.
- Mutacao por troca: opcionalmente troca duas cidades de lugar em um filho.

Depois disso, a populacao da proxima geracao e avaliada e o processo continua ate chegar em `--generations`.

## O que faz `--mutation-rate`

O `--mutation-rate` controla a probabilidade de um filho sofrer mutacao depois do cruzamento.

Neste projeto, a mutacao usada e `swap_mutation`: se a mutacao acontecer, duas posicoes da rota do filho sao sorteadas e trocadas de lugar. Isso mantem a rota valida, porque nenhuma cidade e criada ou removida; apenas muda a ordem de visita.

Exemplos:

- `--mutation-rate 0`: nenhum filho sofre mutacao.
- `--mutation-rate 0.05`: cada filho tem 5% de chance de trocar duas cidades.
- `--mutation-rate 1`: todo filho sofre uma troca de duas cidades.

Uma taxa maior aumenta a exploracao, porque cria mais variacao entre os filhos. Se for alta demais, pode dificultar a estabilizacao da busca, pois muitos filhos ficam distantes da estrutura dos pais. Uma taxa menor preserva mais os padroes que ja estavam funcionando, mas pode reduzir a diversidade e fazer a busca travar em solucoes locais.

## Quantos filhos cada cruzamento deixa

Cada cruzamento entre dois pais gera exatamente 1 filho candidato.

Na formacao da proxima populacao, o algoritmo primeiro copia `--elite-size` individuos. Depois ele faz cruzamentos, um por vez, ate completar o limite de candidatos.

Se `--population-limit` nao for informado, o limite efetivo e `--population-size`. Nesse caso, a quantidade de filhos candidatos por geracao e:

```text
population_size - elite_size
```

Se `--population-limit` for informado, a quantidade de filhos candidatos antes do corte passa a ser:

```text
population_limit - elite_size
```

Por exemplo, com `--population-size 120`, `--population-limit 180` e `--elite-size 1`, cada geracao cria 179 filhos candidatos. Em seguida, o corte aleatorio remove 60 candidatos para voltar para 120 individuos.

## Limite e corte aleatorio da populacao

O argumento `--population-limit` define o tamanho maximo da populacao candidata antes do corte. Quando a geracao cria candidatos ate esse limite, o algoritmo faz um corte aleatorio para reduzir a populacao de volta para `--population-size`.

Esse corte e aleatorio sobre os candidatos da proxima geracao. Portanto, qualquer candidato pode sair no corte, inclusive um filho bom ou ate um individuo copiado pelo elitismo. A melhor rota global continua sendo guardada separadamente, entao o resumo final ainda preserva a melhor solucao encontrada durante toda a execucao.

O `history.csv` registra:

- `population_size`: tamanho da populacao depois do corte.
- `pre_cut_population_size`: tamanho da populacao candidata antes do corte.
- `cut_count`: quantidade de individuos removidos pelo corte.
- `population_round`: contador acumulado de novas populacoes geradas.

## Diversidade genetica

A diversidade genetica mede o quanto as rotas da populacao sao diferentes entre si. Neste projeto, ela e calculada pela diferenca media de posicoes entre pares de rotas, normalizada entre 0 e 1.

Uma diversidade proxima de 1 indica que as rotas ainda estao bem diferentes. Uma diversidade proxima de 0 indica que a populacao ficou muito parecida. Essa metrica ajuda a identificar convergencia prematura, que acontece quando a populacao perde variedade antes de encontrar uma boa solucao.

O `history.csv` registra:

- `diversity`: diversidade media da populacao.
- `unique_routes`: quantidade de rotas unicas naquela geracao.

O grafico `diversity.png` mostra essas duas informacoes ao longo das geracoes.

## Estagnacao e parada antecipada

A estagnacao conta quantas geracoes consecutivas passaram sem melhorar o melhor global. Quando uma geracao encontra uma rota melhor que todas as anteriores, `stagnation_count` volta para 0. Quando nao melhora, esse contador aumenta.

O argumento `--early-stop-rounds` permite parar a execucao antes de `--generations` se o melhor global ficar parado por muitas geracoes:

```powershell
python -m alg_genetic.cli run --seed 42 --early-stop-rounds 50
```

Nesse exemplo, se o melhor global nao melhorar por 50 geracoes consecutivas, o experimento encerra. A geracao final ainda fica registrada no `history.csv`, entao e possivel auditar exatamente quando a parada aconteceu.

O grafico `stagnation.png` mostra a evolucao de `stagnation_count`.

## Grafico de individuos por rodada

O arquivo `population_rounds.png` mostra o total de individuos em cada rodada de nova populacao.

A geracao 0 representa a populacao inicial, entao `population_round` comeca em 0. A cada nova geracao formada, esse contador aumenta em 1. Para cada rodada, o grafico mostra duas linhas:

- `Individuos antes do corte`: total de candidatos gerados naquela rodada.
- `Individuos depois do corte`: total que permanece depois do corte aleatorio.

Quando `--population-limit` nao e usado, as duas linhas ficam sobrepostas, porque o total antes e depois do corte e igual a `--population-size`. Quando `--population-limit` e maior que `--population-size`, a diferenca entre as linhas representa a quantidade removida pelo corte aleatorio naquela rodada.
