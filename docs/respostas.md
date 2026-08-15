# Respostas — Desafio Técnico LH Nautical

---

## Questão 1 — EDA

> **Cenário**
> Antes de qualquer análise, modelagem ou tomada de decisão, é fundamental
> entender o que existe nos dados. O Sr. Almir quer uma resposta simples:
> "Posso confiar nesses dados para tomar decisões?"
>
> Sua missão é realizar uma análise exploratória inicial nas tabelas e
> responder perguntas básicas, porém críticas, sobre volume, distribuição e
> qualidade dos dados.
>
> **Premissas obrigatórias**
> - Utilize apenas a tabela "orders"
> - Não faça limpeza nem tratamento dos dados
> - Apenas observe, agregue e descreva
> - O código deve ser enviado em SQL
>
> **Tarefas**
>
> Parte 1 - Visão geral da tabela orders. Informe:
> - Quantidade total de linhas
> - Intervalo de datas analisado (data mínima e máxima) da coluna created_at
>
> Parte 2 - Análise de valores numéricos. Para a coluna "total", calcule:
> - Valor mínimo
> - Valor máximo
> - Valor médio
>
> Parte 3 - Interpretação. Responda de forma resumida: com base na análise
> exploratória realizada, escreva um breve diagnóstico sobre a
> confiabilidade da tabela para análises futuras. Comente sobre: possíveis
> outliers em "total", qualidade dos dados (valores nulos ou
> inconsistentes), e se você considera que o dataset está pronto para
> análises ou se exigiria tratamento prévio.

### Questão 1.1 — SQL
> Código calculando:
> - Quantidade total de linhas
> - Intervalo de datas analisado (data mínima e máxima)
> - Valor mínimo
> - Valor máximo
> - Valor médio

**Resposta:** [`sql/01_eda_orders.sql`](../sql/01_eda_orders.sql)

### Questão 1.2 — Validação
> Qual é o valor médio registrado na coluna "total"?

**Resposta: R$ 28.704,99**

| Métrica | Valor |
|---|---|
| Quantidade total de linhas | 48.998 |
| Data mínima (`created_at`) | 2020-01-01 01:19:28 |
| Data máxima (`created_at`) | 2026-12-31 23:43:09 |
| `total` mínimo | 32,62 |
| `total` máximo | 127.262,02 |
| `total` médio | 28.704,99 |

### Questão 1.3 — Interpretação
> Com base na análise exploratória realizada, escreva um breve diagnóstico
> sobre a confiabilidade da tabela orders para análises futuras. Comente
> sobre: Possíveis outliers em "total", Qualidade dos dados (valores nulos
> ou inconsistentes), e se você considera que a tabela orders está pronta
> para análises ou se exigiria tratamento prévio ou relacionamento com
> demais tabelas?

**Resposta:**

**Outliers em `total`.** A distribuição é assimétrica à direita: a mediana é
R$ 25.918 e a média R$ 28.705, com máximo de R$ 127.262 (cerca de 5x a
mediana e 1,6x o P99 de R$ 81.766). Existe uma cauda de pedidos de valor alto
que puxa a média para cima. Não há indício de erro de digitação, pois os
valores são plausíveis para varejo náutico, onde uma venda pode ser um cabo
ou um motor completo — mas isso significa que a média isolada não representa
o pedido típico e não deve ser usada sozinha para dimensionar meta ou
estoque.

**Qualidade dos dados.** A tabela é estruturalmente íntegra: nenhum nulo em
`total`, `created_at` ou `customer_id`, nenhum `id` duplicado, nenhum valor
negativo ou zerado, e `total = subtotal - discount_amount` em 100% das
48.998 linhas. O problema é heterogeneidade de conteúdo: a tabela mistura
4.847 pedidos `cancelled` e 2.451 `draft` com 34.365 `paid`, e dois canais
distintos (34.342 e-commerce, 14.656 loja física). Qualquer agregação sem
filtro de `status` soma rascunho e venda cancelada como se fossem
faturamento realizado.

Um segundo achado merece registro: o ticket médio permanece praticamente
constante (cerca de R$ 28.700) em todos os cruzamentos de canal, status e
ano, de 2020 a 2026, enquanto o volume de pedidos mais que dobra — ou seja,
o crescimento do faturamento vem exclusivamente de volume, e a coluna
`total` não discrimina nenhuma das dimensões da tabela. Para análises de
valor por canal ou por produto, será necessário descer à granularidade de
`order_items`.

**A base está pronta?** Para exploração, sim, mas para decisão de diretoria
é preciso tratamento prévio. São necessários três passos: (1) definir com a
área de negócio quais `status` representam receita realizada; (2) segmentar
por canal, já que loja física e e-commerce não são comparáveis; (3) tratar a
cauda de valores altos separadamente. Além disso, `orders` isolada é
insuficiente, pois não permite validar se o total bate com a soma dos itens
(`order_items`), se o pedido foi efetivamente pago (`payments`) ou se foi
devolvido (`returns`). Sem esse relacionamento, o número entregue é
faturamento bruto declarado, não receita.

---

## Questão 2 — Schema

> **Cenário**
> Você foi informado que a empresa que fornece os serviços do ERP não
> permite conexão direta com o banco de dados e a única forma de se obter
> os dados é através dos CSVs já fornecidos.
>
> Para realizar as próximas etapas precisaremos desses dados carregados em
> algum banco de dados e, para isso, precisamos definir o schema desse banco
> primeiro.
>
> Sua missão é desenvolver um código que detecta as colunas de cada tabela a
> partir dos CSV e cria um arquivo final .sql com as instruções de criação
> de cada tabela.
>
> **Premissas obrigatórias**
> - Considere todos os CSV como arquivos de fonte.
> - Utilize obrigatoriamente Python 3.
> - Utilize somente bibliotecas padrão do Python 3 (csv, os, datetime e
>   etc.) e python puro. Soluções que utilizarem bibliotecas como pandas,
>   dask, polars serão desconsideradas.
> - Considere o banco de destino como sendo um PostgreSQL.
>
> **Tarefa**
> - Crie um script python que possa ler os CSV de um diretório e gere um
>   único arquivo de saída (schema.sql) com as instruções de criação de uma
>   tabela para cada arquivo CSV usando somente bibliotecas de acordo com as
>   instruções anteriores.

### Questão 2.1
> Faça o upload de seu código Python

**Resposta:** [`python/02_gerar_schema.py`](../python/02_gerar_schema.py)
(usa somente `csv`, `os`, `re` e `datetime`). Script de apoio usado antes,
para inspecionar tipos e percentuais de nulo por coluna:
[`python/00_inspecionar_csvs.py`](../python/00_inspecionar_csvs.py).

### Questão 2.2
> Faça o upload de seu schema.sql com as instruções de criação das tabelas

**Resposta:** [`sql/schema.sql`](../sql/schema.sql) — 24 tabelas, uma por
CSV, com tipos inferidos por coluna (`INTEGER`/`BIGINT`/`NUMERIC`/`DATE`/
`TIMESTAMP`/`BOOLEAN`/`TEXT`) e `NOT NULL` aplicado a colunas sem valor
vazio no CSV de origem.

---

## Questão 3 — Carregamento

> **Cenário**
> Após a criação do schema é necessário realizar o carregamento desses
> dados nesse banco de dados brutos para facilitar as analises posteriores.
>
> **Premissas obrigatórias**
> - Realize o carregamento de todos os CSVs.
> - Utilize obrigatoriamente Python 3.
> - Utilize qualquer biblioteca necessária (nativa ou externa) para conexão
>   e carregamento dos dados.
> - Não faça tratamentos como: Remoção de nulos ou correção de caracteres
>   especiais
>
> **Tarefa**
> - Escreva um script python para realizar o carregamento de todos os
>   arquivos CSV respeitando o schema criado na questão anterior.

### Questão 3.1
> Faça o upload de seu código Python

**Resposta:** [`python/03_carregar_dados.py`](../python/03_carregar_dados.py)
— usa `psycopg2` e `COPY ... WITH (FORMAT csv, HEADER true, NULL '',
ENCODING 'UTF8')` por tabela, sem nenhuma limpeza de valor (célula vazia vira
`NULL`, nada além disso é alterado).

### Questão 3.2 — Validação
> Qual o total de linhas somadas das seguintes tabelas: customers, orders,
> order_items e payments?

**Resposta: 251.864** — conferido também em
[`sql/03_validacao_linhas.sql`](../sql/03_validacao_linhas.sql).

| Tabela | Linhas |
|---|---|
| customers | 2.000 |
| orders | 48.998 |
| order_items | 147.320 |
| payments | 53.546 |
| **Total** | **251.864** |

---

## Questão 4 — Análise de clientes

> **Cenário**
> A Diretoria da LH Nautical deseja identificar os clientes fieis.
> Diferente de quem compra muito uma única vez, o cliente fiel é o cliente
> que possui um gasto médio alto por transação e navega por diversas
> categorias da loja. O objetivo é mapear o que esses clientes de elite
> estão consumindo para replicar o comportamento em outros segmentos.
>
> **Premissas obrigatórias**
> - Faturamento Total: Soma da coluna total por cliente.
> - Frequência: Contagem total de transações (IDs de venda) por cliente.
> - Ticket Médio: Faturamento Total / Frequência.
> - Diversidade de Categorias: Quantidade de categorias distintas
>   (category_id) que o cliente comprou.
> - Filtro de Elite: Apenas clientes que compraram produtos de 13 ou mais
>   categorias distintas devem ser considerados no ranking.
> - Desempate: Em caso de empate no Ticket Médio, utilize o customer_id em
>   ordem crescente.
>
> **Tarefa**
> - Calcule o Ticket Médio e a Diversidade de Categorias para cada
>   customer_id.
> - Filtre os 10 clientes com o maior Ticket Médio que atendam ao critério
>   de diversidade (13 ou + categorias).
> - Para este grupo específico de 10 clientes, identifique qual categoria
>   de produto concentra a maior quantidade total de itens comprados
>   (sum(quantity)).

### Questão 4.1 — Código SQL
> Código calculando:
> - O Ticket Médio e a Diversidade de categorias por cliente.
> - A identificação e filtro dos 10 clientes "Fiéis" (maior Ticket Médio
>   entre aqueles com diversidade >= 13 categorias).

**Resposta:** [`sql/04_clientes_fieis.sql`](../sql/04_clientes_fieis.sql)

**Top 10 clientes fiéis:**

| # | customer_id | Faturamento | Freq. | Ticket médio | Categorias |
|---|---|---|---|---|---|
| 1 | 22 | 1.087.838,44 | 26 | 41.839,94 | 14 |
| 2 | 1477 | 916.262,58 | 22 | 41.648,30 | 14 |
| 3 | 929 | 1.082.775,89 | 26 | 41.645,23 | 14 |
| 4 | 1116 | 655.737,20 | 16 | 40.983,58 | 14 |
| 5 | 1691 | 815.471,30 | 20 | 40.773,57 | 14 |
| 6 | 774 | 726.127,99 | 18 | 40.340,44 | 14 |
| 7 | 1470 | 1.040.553,09 | 26 | 40.021,27 | 14 |
| 8 | 1599 | 997.616,46 | 25 | 39.904,66 | 14 |
| 9 | 965 | 677.297,78 | 17 | 39.841,05 | 14 |
| 10 | 1722 | 1.146.455,22 | 29 | 39.532,94 | 14 |

**Categoria com maior volume de itens no Top 10:** Hélices (id 8) —
**492 itens**, seguida por Coletes Salva-Vidas (393), Eletrônica Náutica
(392) e Âncoras (387).

### Questão 4.2 — Explique
> - Como você chegou nas categorias mais vendidas? (mapeamento da cadeia de
>   chaves)
> - Qual lógica utilizou para filtrar os clientes com diversidade mínima?
> - Como garantiu que a contagem de itens refletisse apenas os Top 10?

**Resposta:**

**1. Como cheguei nas categorias mais vendidas (mapeamento da cadeia de
chaves).** A `order_items` não possui `product_id`, como visto na inspeção
dos CSVs. A ligação com o produto passa obrigatoriamente pela tabela de
variantes: `orders.customer_id` → `orders.id` = `order_items.order_id` →
`order_items.product_variant_id` = `product_variants.id` →
`product_variants.product_id` = `products.id` → `products.category_id` =
`categories.id`. Só depois de percorrer os cinco níveis é possível somar
`quantity` por categoria e trazer o nome legível.

**2. Lógica do filtro de diversidade mínima.** Contei
`COUNT(DISTINCT p.category_id)` por cliente em uma CTE isolada e apliquei
`WHERE qtd_categorias >= 13`. A separação em CTE não é estética: o JOIN com
`order_items` multiplica as linhas de `orders` (um pedido com 5 itens vira 5
linhas). Se faturamento e frequência fossem calculados depois desse JOIN, o
`SUM(total)` contaria cada pedido uma vez por item e o faturamento
estouraria. Por isso a CTE de métricas toca somente `orders`, e as duas CTEs
se encontram apenas no JOIN final, já na granularidade de cliente.

Vale registrar que verifiquei o efeito real do filtro: como o catálogo tem
apenas 14 categorias e 1.971 dos 2.000 clientes da base atingem o corte de
13+, o critério de diversidade quase não restringe o universo nesta base —
quem ordena o ranking é efetivamente o ticket médio. Os 10 selecionados têm
todos as 14 categorias.

**3. Como garanti que a contagem refletisse apenas o Top 10.** Materializei
os 10 `customer_id` na CTE `top_10_fieis`, com o mesmo
`ORDER BY ticket_medio DESC, customer_id ASC LIMIT 10` da consulta
principal, e usei essa CTE como filtro por JOIN na agregação de categorias.
Como o JOIN é interno e parte do Top 10, nenhum cliente fora do recorte
consegue contribuir para o `SUM(quantity)`.

---

## Questão 5 — Dimensão de calendário

> **Cenário**
> O Sr. Almir quer saber: "Qual é o dia da semana (Segunda, Terça...), nas
> lojas fisicas, temos a pior média de vendas?" para decidir se vale a pena
> fechar a loja nesses dias.
>
> Um estagiário fez um GROUP BY dia_semana direto na tabela de vendas e
> disse que o Domingo era ótimo, com média de R$5.000,00.
>
> O problema: O estagiário esqueceu que em muitos Domingos a loja abriu mas
> vendeu zero. Como esses dias não existem na tabela de vendas (orders),
> eles foram ignorados no cálculo da média, inflando o resultado. Precisamos
> corrigir isso utilizando um calendário de datas (dimensão de datas)
>
> **Premissas obrigatórias**
> - O período de análise deve considerar todas as datas entre a menor e a
>   data atual da venda presentes no arquivo.
> - A loja esteve aberta em todos os dias do período (inclusive fins de
>   semana).
> - Considere apenas as lojas fisicas (= pos)
> - Dias sem registro na tabela de vendas devem ser considerados como valor
>   da venda = 0.
> - "Vendas diárias" correspondem à soma de valor da venda por dia.
> - A média de vendas por dia da semana deve considerar todos os dias do
>   calendário, inclusive os dias sem venda.
> - O nome do dia da semana deve ser apresentado em português
>   (Segunda-feira, Terça-feira, etc.).
>
> **Tarefa**
> - Construa uma dimensão de datas utilizando sql
> - Cruze a dimensão de datas com a tabela de vendas para análise.

### Questão 5.1 — Código SQL
> Código com:
> - Desenvolvimento de um calendário com os dias da semana (em portugues)
> - LEFT JOIN entre o calendário e a tabela de vendas agregação de vendas
>   por dia (soma de valor_venda), substituição de valores nulos por zero
>   para dias sem vendas

**Resposta:** [`sql/05_calendario_vendas.sql`](../sql/05_calendario_vendas.sql)

**Resposta ao Sr. Almir:** o pior dia é a **Quinta-feira**, com média de
R$ 157.154,32 por dia. O domingo, apontado pelo estagiário como ótimo, é na
verdade o **segundo pior** (R$ 157.616,13).

| Dia da semana | Dias no calendário | Dias sem venda | Média/dia |
|---|---|---|---|
| Quinta-feira | 366 | 20 | 157.154,32 |
| Domingo | 365 | 12 | 157.616,13 |
| Segunda-feira | 365 | 7 | 158.241,15 |
| Sábado | 365 | 11 | 164.858,27 |
| Terça-feira | 365 | 8 | 166.118,83 |
| Sexta-feira | 365 | 10 | 170.193,68 |
| Quarta-feira | 366 | 10 | 173.605,44 |

Período: 01/01/2020 a 31/12/2026, canal `pos`.

### Questão 5.2 — Explique
> - Por que é necessário utilizar uma tabela de datas (calendário) em vez de
>   agrupar diretamente a tabela de vendas?
> - O que aconteceria com a média de vendas se um dia da semana tivesse
>   muitos dias sem nenhuma venda registrada?

**Resposta:**

**1. Por que uma tabela de datas em vez de agrupar direto a tabela de
vendas.** A `orders` só registra dias em que houve venda. Um domingo em que
a loja abriu e faturou zero simplesmente não existe como linha. Ao fazer
`GROUP BY dia_semana` direto, o denominador da média passa a ser "dias com
venda" em vez de "dias abertos", e a conta deixa de responder à pergunta
feita. A dimensão de calendário gera o universo completo de dias do
período, e o `LEFT JOIN` com `COALESCE(valor, 0)` reintroduz os zeros,
restaurando o denominador correto.

**2. O que aconteceria com muitos dias sem venda.** A média fica
artificialmente inflada, de forma proporcional à quantidade de dias
zerados. É exatamente o erro do estagiário: ele achou o domingo excelente
porque dividiu o faturamento apenas pelos domingos com movimento. O risco de
negócio é assimétrico: a decisão em jogo é fechar a loja, e o cálculo errado
pode apontar o dia errado.

Neste dataset a quantidade de dias zerados varia pouco entre os dias da
semana (de 7 a 20), então o ranking não se alterou drasticamente, mas a
conclusão do estagiário já se inverte: o domingo não é o melhor dia, é o
segundo pior, e o pior de todos passa a ser a quinta-feira, justamente o dia
com mais dias sem venda (20).

Além disso, pelo método do estagiário, a segunda-feira apareceria como o
pior dia (R$ 161.335). Com a correção, ela sobe para o terceiro lugar. Se a
decisão de fechar a loja tivesse sido tomada com o número inflado, seria no
dia errado. Ou seja, mesmo uma diferença pequena no denominador foi
suficiente para mudar a recomendação.

---

## Questão 6 — Previsão de demanda

> **Cenário**
> O Sr. Almir está furioso. No último verão, o estoque de "Coletes
> Salva-Vidas" acabou em 3 meses, e a empresa perdeu milhares de reais em
> vendas. Por outro lado, compraram "Âncoras" demais e elas estão
> enferrujando no galpão. Gabriel Santos, o Tech Lead, disse que não dá
> mais para confiar no "feeling". Ele quer um modelo preditivo que diga
> exatamente quantas unidades venderemos no próximo mês para ajustar as
> compras com fornecedores.
>
> **Premissas obrigatórias**
> - O período de treino deve incluir dados até 31/12/2025.
> - O período de teste deve ser o primeiro trimestre de 2026.
> - A previsão deve ser feita em base mensal.
> - Considere apenas o produto: "Bússola de Bordo 702"
>
> **Tarefa**
> 1. Utilize os datasets products.csv, product_variants, orders.csv e
>    order_items.csv para criar um dataset unificado que facilite a criação
>    do modelo preditivo.
> 2. Construa um modelo baseline simples, utilizando: Média móvel dos
>    últimos 3 meses de vendas (considerando apenas dados anteriores à data
>    prevista).
> 3. Gere a previsão mensal de vendas para o primeiro trimestre de 2026.
> 4. Compare as previsões com os valores reais do período de teste
>    utilizando a métrica: MAE (Mean Absolute Error)
> 5. Responda objetivamente:
>    a. O baseline é adequado para esse produto?
>    b. Cite uma limitação desse método.

### Questão 6.1 — Código em python
> Adicione o código python usado para construção do modelo.

**Resposta:** [`python/06_previsao_demanda.py`](../python/06_previsao_demanda.py)
— lê os 4 CSVs exigidos (`products.csv`, `product_variants.csv`,
`orders.csv`, `order_items.csv`) diretamente de `data/lh_nautical_csv` e
faz os merges em `pandas`, sem depender do banco carregado na questão 3.

**Achado de qualidade de dados:** o nome "Bússola de Bordo 702" corresponde
a **dois `product_id`** na tabela `products` (74 e 240), com marcas e
categorias diferentes, nenhuma das quais (Hélices, Âncoras) corresponde
semanticamente ao produto. Como o enunciado identifica o produto pelo nome,
o cenário principal agrega os dois cadastros; o script também reporta, como
análise de sensibilidade, o cenário considerando apenas o `product_id` mais
antigo (74). Ver discussão em [nota abaixo](#nota-sobre-a-ambiguidade-de-product_id-na-questão-6).

### Questão 6.2 — Validação
> Utilizando seu modelo treinado, qual é a soma total da previsão de vendas
> (arredondada para número inteiro) para o 'Bússola de Bordo 702' durante o
> primeiro trimestre de 2026?

**Resposta: 113 unidades** (cenário principal, agregando os dois
`product_id`)

| Mês | Previsto | Real | Erro absoluto |
|---|---|---|---|
| 2026-01 | 38,67 | 79 | 40,33 |
| 2026-02 | 40,22 | 68 | 27,78 |
| 2026-03 | 33,63 | 60 | 26,37 |
| **Total** | **112,52 → 113** | **207** | — |

**MAE = 31,49 unidades.**

Cenários alternativos calculados: apenas `product_id` 74 → total 72,
MAE 28,03. Walk-forward (incorporando o real observado a cada mês) → total
149, MAE 19,44.

**a) O baseline é adequado para esse produto?** Não. O MAE de 31,5 unidades
equivale a 46% da demanda real média do trimestre (69 unidades/mês). O
modelo subestimou os três meses consecutivamente: previu 113 unidades
contra 207 reais, uma ruptura de 94 unidades. Aplicado à compra com
fornecedor, esse baseline reproduziria exatamente o problema do colete
salva-vidas que originou o pedido do Sr. Almir.

**b) Uma limitação:** a média móvel não modela sazonalidade nem tendência.
Ela projeta o passado recente para frente. Como dezembro/2025 foi um mês
fraco (22 unidades contra 60 em novembro), ele entrou na janela e puxou toda
a previsão para baixo justamente quando a demanda subia.

### Questão 6.3 — Explique
> - Como o baseline foi construído?
> - Como evitou data leakage?
> - Uma limitação do modelo proposto.

**Resposta:**

**1. Como o baseline foi construído.** Unifiquei os quatro datasets exigidos
(`order_items` → `orders` → `product_variants` → `products`), filtrei pelo
produto, agreguei `quantity` por mês e preenchi com zero os meses sem venda.
Sem isso a média móvel pularia períodos vazios e superestimaria a demanda. A
previsão de cada mês é a média das 3 observações imediatamente anteriores.

**2. Como evitei data leakage.** O histórico usado termina em 31/12/2025. A
previsão é gerada de forma recursiva: para prever fevereiro, são usados
novembro, dezembro e a *previsão* de janeiro — nunca o valor real de
janeiro/2026. Os dados de teste só são acessados no cálculo do MAE, depois
de todas as previsões estarem fechadas. Reportei também a variante
walk-forward (que incorpora o real já observado a cada passo, prática
legítima em produção, MAE 19,44) como análise de sensibilidade, deixando
explícita a ambiguidade do enunciado quanto a "dados anteriores à data
prevista".

**3. Uma limitação do modelo proposto.** Além da ausência de sazonalidade e
tendência, a versão recursiva achata a série a cada passo: como cada
previsão realimenta a janela, o modelo converge para um valor constante e
perde qualquer capacidade de acompanhar uma virada de patamar. Isso é
visível nos resultados: as previsões caem de 38,67 para 33,63 enquanto a
demanda real está em 79, 68 e 60. A comparação com o walk-forward confirma o
diagnóstico: o mesmo modelo, apenas com correção mensal pelo dado real,
reduz o MAE de 31,49 para 19,44.

#### Nota sobre a ambiguidade de `product_id` na Questão 6
O enunciado identifica o produto apenas pelo nome ("Bússola de Bordo 702"),
mas a base tem dois cadastros distintos com esse nome. Documentei os dois
cenários (agregado = 113, apenas id 74 = 72) para deixar a decisão auditável
em vez de escolher silenciosamente um dos dois.

---

## Questão 7 — Sistema de recomendação

> **Cenário**
> A Marina percebeu que clientes que compram lanchas quase sempre esquecem
> de levar a defensa (proteção lateral). Ela quer implementar uma vitrine de
> "Quem comprou isso, também levou..." no site.
>
> Como não temos ferramentas de Big Data caras, você precisará criar um
> motor de recomendação, baseado na similaridade de compra dos clientes.
>
> Identificar qual produto deve ser recomendado junto ao item "Motor de Popa
> 1949", com base na similaridade de comportamento de compra dos clientes.
>
> **Tarefa**
> 1. Crie uma matriz de interação Usuário × Produto obedecendo às regras
>    abaixo:
>    a. Linhas: id_cliente
>    b. Colunas: id_produto
>    c. Valor da célula:
>    d. 1 se o cliente comprou ao menos uma vez o produto
>    e. 0 caso contrário
>    f. Ignore a quantidade comprada (presença/ausência apenas)
> 2. Cálculo de Similaridade entre Produtos
>    a. Calcule a Similaridade de Cosseno (Cosine Similarity) entre os
>       vetores dos produtos
>    b. A similaridade deve ser calculada produto × produto, com base nos
>       clientes que compraram cada item
> 3. Ranking de Produtos Similares
>    a. Considere o produto "Motor de Popa 1949" como item de referência
>    b. Gere um ranking com os nomes dos 5 produtos mais similares a ele
>    c. Desconsidere o próprio motor no ranking

### Questão 7.1 — Código em python
> Script em python que:
> - Constrói a matriz usuário–item
> - Calcula a similaridade de cosseno
> - Gera o ranking de similaridade
>
> Bibliotecas permitidas: pandas, numpy, sklearn (opcional, para cosine
> similarity)

**Resposta:** [`python/07_recomendacao.py`](../python/07_recomendacao.py)
(bibliotecas usadas: `pandas` e `sklearn.metrics.pairwise.cosine_similarity`,
dentro da lista permitida pelo enunciado). Os pares cliente–produto são
montados lendo `order_items.csv`, `orders.csv`, `product_variants.csv` e
`products.csv` diretamente, sem conexão com banco de dados.

Matriz de interação: **2.000 clientes × 496 produtos** (densidade 13,64%).
Quatro dos 500 produtos do catálogo nunca foram vendidos e por isso não
aparecem na matriz.

### Questão 7.2 — Validação
> Qual é o nome do produto com MAIOR similaridade ao "Motor de Popa 1949"?

**Resposta:**

O ranking bruto retorna `asdf` (0,2789), que é um **cadastro inválido** na
tabela `products`: aparece em dois `product_id` (187 e 342), ambos com
`is_active = TRUE`, ao lado de outros dois registros-lixo chamados `TBD`
(id 66) e `NAO INFORMADO`. Desconsiderando cadastros inválidos, o produto
mais similar é **Motor de Popa 5331** (0,2566).

**Resposta: Motor de Popa 5331**, com a ressalva registrada acima.

| # | Produto | Similaridade |
|---|---|---|
| 1 | Motor de Popa 5331 | 0,2566 |
| 2 | Cabo Náutico 2105 | 0,2562 |
| 3 | Vela Mestra 1913 | 0,2558 |
| 4 | Defensa Náutica 3153 | 0,2529 |
| 5 | Sonar Transducer 7193 | 0,2475 |

### Questão 7.3 — Explique
> - Como a matriz foi construída?
> - O que significa a similaridade de cosseno nesse contexto?
> - Uma limitação desse método de recomendação.

**Resposta:**

**1. Como a matriz foi construída.** Cruzei `order_items` com `orders`,
`product_variants` e `products` para obter os pares cliente–produto
distintos, e montei um pivot com `customer_id` nas linhas e o nome do
produto nas colunas. O valor é binário (`aggfunc='max'` sobre uma flag = 1),
então comprar 1 ou 50 unidades gera exatamente o mesmo sinal, conforme a
regra de presença/ausência do enunciado.

**2. O que significa a similaridade de cosseno neste contexto.** Cada
produto vira um vetor no espaço dos 2.000 clientes, com 1 nas posições dos
clientes que o compraram. O cosseno mede o ângulo entre dois desses
vetores, ou seja, o grau de sobreposição da base de compradores. Valor
próximo de 1 significa que praticamente as mesmas pessoas compram os dois
itens; 0 significa que não há nenhum cliente em comum. A vantagem sobre uma
contagem bruta de co-ocorrência é a normalização pelo tamanho do vetor: sem
ela, um best-seller apareceria no topo de todos os rankings apenas por ter
muitos compradores.

**3. Uma limitação desse método.** Nesta base a limitação mais grave é a
**baixa separação entre os scores**: os cinco primeiros ficam entre 0,2566 e
0,2475, com diferença de apenas 0,004 entre o 1º e o 4º colocado. Uma
distância dessa ordem indica ruído: pequenas variações na base
reembaralhariam o ranking. O motor está tecnicamente correto, mas o padrão
de compra desta base não é forte o suficiente para sustentar uma
recomendação confiável.

Somam-se a isso duas limitações estruturais do método: o **cold start**
(4 dos 500 produtos nunca foram vendidos e por isso não existem na matriz,
justamente os casos em que a recomendação mais agregaria valor) e o fato de
que, ao ignorar quantidade e data, o modelo trata como equivalentes uma
compra de 2020 e uma de 2026, e não distingue complementaridade real
(motor + defensa) de simples coincidência de perfil de cliente.

Vale registrar que o ranking bruto foi liderado por um cadastro inválido
(`asdf`), o que reforça a necessidade de uma camada de curadoria de catálogo
antes de qualquer vitrine automática entrar em produção.
