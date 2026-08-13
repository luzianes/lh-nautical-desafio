
-- Análise Exploratória (EDA) da tabela ORDERS
--   Parte 1: volume total de linhas e intervalo de datas (created_at)
--   Parte 2: mínimo, máximo e média da coluna total

SELECT
    COUNT(*)                       AS qtd_total_linhas,
    MIN(created_at)                AS data_minima,
    MAX(created_at)                AS data_maxima,
    MIN(total)                     AS total_minimo,
    MAX(total)                     AS total_maximo,
    ROUND(AVG(total)::numeric, 2)  AS total_medio
FROM orders;


-- Integridade e valores suspeitos
-- Sustenta o diagnóstico de qualidade pedido na Parte 3 (questão 1.3).

SELECT
    COUNT(*)                                      AS linhas,
    COUNT(*) - COUNT(id)                          AS id_nulo,
    COUNT(*) - COUNT(DISTINCT id)                 AS id_duplicado,
    COUNT(*) - COUNT(total)                       AS total_nulo,
    COUNT(*) - COUNT(created_at)                  AS created_at_nulo,
    COUNT(*) - COUNT(customer_id)                 AS customer_id_nulo,
    COUNT(*) FILTER (WHERE total < 0)             AS total_negativo,
    COUNT(*) FILTER (WHERE total = 0)             AS total_zero,
    -- inconsistência contábil: total deveria ser subtotal - discount_amount
    COUNT(*) FILTER (
        WHERE ROUND(total::numeric, 2)
           <> ROUND((subtotal - discount_amount)::numeric, 2)
    )                                             AS total_nao_bate_subtotal
FROM orders;


-- Distribuição de "total" (detecção de outliers)
-- Comparar mediana x média x P99 x máximo revela assimetria e cauda longa.

SELECT
    MIN(total)                                            AS minimo,
    PERCENTILE_CONT(0.25) WITHIN GROUP (ORDER BY total)   AS p25,
    PERCENTILE_CONT(0.50) WITHIN GROUP (ORDER BY total)   AS mediana,
    ROUND(AVG(total)::numeric, 2)                         AS media,
    PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY total)   AS p75,
    PERCENTILE_CONT(0.99) WITHIN GROUP (ORDER BY total)   AS p99,
    MAX(total)                                            AS maximo,
    ROUND(STDDEV(total)::numeric, 2)                      AS desvio_padrao
FROM orders;


-- Composição da base por canal e status

SELECT
    channel,
    status,
    COUNT(*)                       AS qtd_pedidos,
    ROUND(AVG(total)::numeric, 2)  AS ticket_medio,
    ROUND(SUM(total)::numeric, 2)  AS faturamento
FROM orders
GROUP BY channel, status
ORDER BY channel, qtd_pedidos DESC;


-- Distribuição temporal por ano

SELECT
    EXTRACT(YEAR FROM created_at)::int  AS ano,
    COUNT(*)                            AS qtd_pedidos,
    ROUND(AVG(total)::numeric, 2)       AS ticket_medio,
    ROUND(SUM(total)::numeric, 2)       AS faturamento
FROM orders
GROUP BY 1
ORDER BY 1;