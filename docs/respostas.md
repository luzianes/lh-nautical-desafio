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