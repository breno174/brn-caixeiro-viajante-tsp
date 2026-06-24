# Explanation

## Metodologia usada

Este projeto aplica um Algoritmo Genetico ao Problema do Caixeiro Viajante (TSP). Cada individuo e uma permutacao dos indices das cidades. Portanto, cada cromossomo representa uma rota que visita todas as cidades exatamente uma vez.

A aptidao e avaliada pela distancia total do ciclo fechado. Quanto menor a distancia, melhor o individuo. O calculo inclui o retorno da ultima cidade para a primeira.

O processo usa as seguintes etapas:

1. Cria uma populacao inicial aleatoria com `--population-size` individuos.
2. Avalia a distancia de todas as rotas.
3. Embaralha os individuos e forma casais.
4. Cada casal produz dois filhos por Ordered Crossover.
5. Cada filho pode sofrer mutacao de forma independente.
6. Pais e filhos permanecem juntos, aumentando a populacao.
7. Quando o limite e ultrapassado, aplica o corte por batches.
8. Repete o ciclo ate o limite de geracoes ou a parada por estagnacao.

## Crescimento da populacao

`--population-size` define somente o tamanho inicial. Cada primeiro individuo e criado de forma aleatoria: o algoritmo comeca com a lista de todas as cidades e embaralha sua ordem, produzindo uma permutacao valida. O processo e repetido ate completar a populacao inicial. Nenhum individuo inicial e escolhido por aptidao, porque as distancias ainda serao avaliadas depois da criacao. Quando `--seed` e informado, a mesma sequencia de sorteios e rotas iniciais pode ser reproduzida.

O limite e definido por `--population-limit`. Quando esse argumento nao e informado, o limite efetivo e duas vezes a populacao inicial.

Com a configuracao padrao:

```text
Geracao 0: 80 individuos
Geracao 1: 80 pais + 80 filhos = 160
Geracao 2: 160 pais + 160 filhos = 320, depois corte para 160
Geracao 3: 160 pais + 160 filhos = 320, depois corte para 160
```

Todos os individuos participam da formacao de casais. Para uma populacao par, a quantidade de casais e `population_size / 2`. Para uma populacao impar, o ultimo individuo recebe outro parceiro sorteado.

## Cruzamento e descendentes

Cada casal gera exatamente dois filhos:

- O primeiro usa o pai A como base e o pai B como complemento.
- O segundo usa o pai B como base e o pai A como complemento.

O Ordered Crossover preserva uma parte da ordem de um pai e completa a rota com as cidades do outro, sem repetir ou remover cidades.

## O que faz `--mutation-rate`

`--mutation-rate` e a probabilidade independente de cada filho sofrer mutacao depois do cruzamento.

A mutacao usada e `swap_mutation`: duas posicoes da rota sao sorteadas e trocadas. A rota continua valida porque nenhuma cidade e criada ou removida.

- `--mutation-rate 0`: nenhum filho sofre mutacao.
- `--mutation-rate 0.05`: cada filho tem 5% de probabilidade de sofrer uma troca.
- `--mutation-rate 1`: todos os filhos sofrem uma troca.

Uma taxa baixa preserva mais estruturas herdadas. Uma taxa maior aumenta a exploracao, mas pode destruir estruturas boas se for excessiva.

## Corte por batches

Quando pais e filhos ultrapassam o limite, todos os candidatos sao embaralhados e divididos em grupos balanceados. A quantidade padrao e oito e pode ser alterada com `--survivor-batches`.

Cada batch recebe uma cota proporcional de sobreviventes:

1. O individuo de menor distancia do batch e protegido.
2. As vagas restantes do batch sao preenchidas aleatoriamente.
3. A soma das cotas e exatamente igual ao limite da populacao.

Esse mecanismo usa elitismo local controlado. Ele nao seleciona somente os melhores individuos globais. Assim, preserva uma boa solucao de cada grupo e ainda permite que individuos variados sobrevivam.

Elitismo nao e necessariamente um erro. Preservar poucos individuos bons pode impedir a perda da melhor solucao. O risco aparece quando a pressao seletiva e alta demais, pois a populacao pode perder diversidade e convergir prematuramente. A divisao em grupos reduz a velocidade com que um unico individuo domina toda a populacao.

Referencias relacionadas:

- [Beneficios da diversidade populacional](https://arxiv.org/abs/1801.10087)
- [Restricted Tournament Selection](https://arxiv.org/abs/2201.06485)
- [Equilibrio entre diversidade e qualidade](https://arxiv.org/abs/1702.03594)

## Diversidade genetica

A diversidade e calculada comparando as arestas das rotas. Duas rotas que usam as mesmas ligacoes entre cidades possuem diversidade zero, mesmo que tenham pontos iniciais diferentes ou sentidos inversos.

Isso e adequado ao TSP simetrico porque as rotas abaixo representam o mesmo ciclo:

```text
0 -> 1 -> 2 -> 3 -> 0
2 -> 3 -> 0 -> 1 -> 2
3 -> 2 -> 1 -> 0 -> 3
```

`diversity` varia entre 0 e 1. `unique_routes` tambem considera rotacoes e inversoes como a mesma rota.

## Estagnacao

`stagnation_count` registra quantas geracoes consecutivas passaram sem melhorar o melhor global. `--early-stop-rounds` encerra a execucao quando esse contador chega ao valor configurado.

```powershell
python -m alg_genetic.cli run --seed 42 --early-stop-rounds 50
```

## Auditoria dos artefatos

O `history.csv` registra:

- `parent_count`: pais usados na rodada.
- `couple_count`: casais formados.
- `child_count`: filhos gerados.
- `pre_cut_population_size`: total de pais e filhos antes do corte.
- `population_size`: total depois do corte.
- `survivor_batches`: grupos usados no corte.
- `protected_count`: campeoes locais protegidos.
- `cut_count`: individuos removidos.
- Metricas de distancia, diversidade e estagnacao.

O `best_route_steps.csv` registra cada deslocamento, incluindo origem, destino, distancia do passo e distancia acumulada. O ultimo passo retorna ao ponto inicial.

Os graficos `best_route.png` e `best_route_sequence.png` possuem objetivos diferentes. O primeiro identifica as cidades pelos IDs. O segundo mostra a ordem de visita, as setas dos passos, o inicio e o retorno que fecha o ciclo.

## Conceitos que podem entrar depois

O projeto ainda pode ser ampliado com:

- Busca local 2-opt ou 3-opt para melhorar rotas depois do cruzamento.
- Comparacao entre Ordered Crossover, PMX e Edge Recombination.
- Probabilidade de crossover configuravel.
- Modelo de ilhas com migracao entre subpopulacoes.
- Crowding ou Restricted Tournament Selection baseado em similaridade.
- Limite de idade dos individuos.
- Parada por uma distancia-alvo conhecida.
- Multiplas execucoes com seeds diferentes e analise estatistica.

Mutacao adaptativa nao faz parte do escopo atual.
