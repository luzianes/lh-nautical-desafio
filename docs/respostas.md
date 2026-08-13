### 1.3 — Diagnóstico de confiabilidade

**Outliers em `total`.** A distribuição é assimétrica à direita: a mediana é
R$ 25.918 e a média R$ 28.705, com máximo de R$ 127.262 (cerca de 5x a
mediana e 1,6x o P99 (R$ 81.766)). Existe uma cauda de pedidos de valor alto
que puxa a média para cima. Não há indício de erro de digitação, pois os valores
são plausíveis para varejo náutico, onde uma venda pode ser um cabo ou um
motor completo, mas significa que a média isolada não representa o pedido
típico e não deve ser usada sozinha para dimensionar meta ou estoque.

**Qualidade dos dados.** A tabela é estruturalmente íntegra: nenhum nulo em
`total`, `created_at` ou `customer_id`, nenhum `id` duplicado, nenhum valor
negativo ou zerado, e `total = subtotal - discount_amount` em 100% das
48.998 linhas. O problema é heterogeneidade de
conteúdo: a tabela mistura 4.847 pedidos `cancelled` e 2.451 `draft` com
34.365 `paid`, e dois canais distintos (34.342 e-commerce, 14.656 loja
física). Qualquer agregação sem filtro de `status` soma rascunho e venda
cancelada como se fossem faturamento realizado.

Um segundo achado merece registro: o ticket médio permanece praticamente
constante (cerca de R$ 28.700) em todos os cruzamentos de canal, status e ano, de
2020 a 2026, enquanto o volume de pedidos mais que dobra, ou seja, o
crescimento do faturamento vem exclusivamente de volume, e a coluna `total`
não discrimina nenhuma das dimensões da tabela. Para análises de valor por
canal ou por produto, será necessário descer à granularidade de
`order_items`.

**A base está pronta?** Para exploração, sim, mas para decisão de diretoria é 
preciso tratamento prévio. São necessários três passos: (1) definir com a área de
negócio quais `status` representam receita realizada; (2) segmentar por canal,
já que loja física e e-commerce não são comparáveis; (3) tratar a cauda de
valores altos separadamente. Além disso, `orders` isolada é
insuficiente, pois não permite validar se o total bate com a soma dos itens
(`order_items`), se o pedido foi efetivamente pago (`payments`) ou se foi
devolvido (`returns`). Sem esse relacionamento, o número entregue é
faturamento bruto declarado, não receita.

## Questão 3.2 — Total de linhas somadas

**251864**

| Tabela | Linhas |
|---|---|
| customers | 2.000 |
| orders | 48.998 |
| order_items | 147.320 |
| payments | 53.546 |
| **Total** | **251.864** |

## Questão 4 — Análise de clientes

**Top 10 clientes fiéis** (maior ticket médio, com 13+ categorias):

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

**Categoria com maior volume de itens no Top 10:** Hélices (id 8) — **492 itens**.
Seguida por Coletes Salva-Vidas (393), Eletrônica Náutica (392) e Âncoras (387).

### 4.2 — Explicação

**1. Como cheguei nas categorias mais vendidas (mapeamento da cadeia de chaves).**
A `order_items` não possui `product_id`, como visto na inspeção
dos CSVs. Assim, a ligação com o produto passa obrigatoriamente pela tabela de
variantes. A cadeia completa é: `orders.customer_id` → `orders.id` =
`order_items.order_id` → `order_items.product_variant_id` =
`product_variants.id` → `product_variants.product_id` = `products.id` →
`products.category_id` = `categories.id`. Só depois de percorrer os cinco
níveis é possível somar `quantity` por categoria e trazer o nome legível.

**2. Lógica do filtro de diversidade mínima.**
Contei `COUNT(DISTINCT p.category_id)` por cliente em uma CTE isolada e
apliquei `WHERE qtd_categorias >= 13`. A separação em CTE não é estética: o
JOIN com `order_items` multiplica as linhas de `orders` (um pedido com 5 itens
vira 5 linhas). Se faturamento e frequência fossem calculados depois desse
JOIN, o `SUM(total)` contaria cada pedido uma vez por item e o faturamento
estouraria. Por isso a CTE de métricas toca somente `orders`, e as duas CTEs
se encontram apenas no JOIN final, já na granularidade de cliente.

Vale registrar que verifiquei o efeito real do filtro: como o catálogo tem
apenas 14 categorias e praticamente toda a base de 2.000 clientes atinge o
corte de 13+, o critério de diversidade quase não restringe o universo nesta
base: quem ordena o ranking é efetivamente o ticket médio. Os 10
selecionados têm todos as 14 categorias.

**3. Como garanti que a contagem refletisse apenas o Top 10.**
Materializei os 10 `customer_id` na CTE `top_10_fieis`, com o mesmo
`ORDER BY ticket_medio DESC, customer_id ASC LIMIT 10` da consulta principal,
e usei essa CTE como filtro por JOIN na agregação de categorias. Como o JOIN
é interno e parte do Top 10, nenhum cliente fora do recorte consegue
contribuir para o `SUM(quantity)`.

## Questão 5 — Dimensão de calendário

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

### 5.2 — Explicação

**1. Por que uma tabela de datas em vez de agrupar direto a tabela de vendas.**
A `orders` só registra dias em que houve venda. Um domingo em que a loja abriu
e faturou zero simplesmente não existe como linha. Ao fazer `GROUP BY
dia_semana` direto, o denominador da média passa a ser "dias com venda" em vez
de "dias abertos" e a conta deixa de responder à pergunta feita. A dimensão de
calendário gera o universo completo de dias do período, e o `LEFT JOIN` com
`COALESCE(valor, 0)` reintroduz os zeros, restaurando o denominador correto.

**2. O que aconteceria com muitos dias sem venda.**
A média fica artificialmente inflada, de forma proporcional à quantidade de
dias zerados. É exatamente o erro do estagiário: ele achou o domingo excelente
porque dividiu o faturamento apenas pelos domingos com movimento. O risco de
negócio é assimétrico: a decisão em jogo é fechar a loja, e o cálculo errado
pode apontar o dia errado.

Neste dataset a quantidade de dias zerados varia pouco entre os dias da semana
(de 7 a 20), então o ranking não se alterou drasticamente. Mas a conclusão do
estagiário já se inverte: o domingo não é o melhor dia, é o segundo pior, e o
pior de todos passa a ser a quinta-feira, justamente o dia com mais dias sem
venda (20). Ou seja, mesmo uma diferença pequena no denominador foi suficiente
para mudar a recomendação.