-- Clientes Fiéis (alto ticket médio + alta diversidade)

WITH metricas_cliente AS (
    -- Faturamento, frequência e ticket médio na granularidade de PEDIDO
    SELECT
        customer_id,
        SUM(total)                       AS faturamento_total,
        COUNT(DISTINCT id)               AS frequencia,
        SUM(total) / COUNT(DISTINCT id)  AS ticket_medio
    FROM orders
    WHERE customer_id IS NOT NULL
    GROUP BY customer_id
),

diversidade_cliente AS (
    -- Quantas categorias distintas cada cliente já comprou
    SELECT
        o.customer_id,
        COUNT(DISTINCT p.category_id) AS qtd_categorias
    FROM orders o
    JOIN order_items      oi ON oi.order_id           = o.id
    JOIN product_variants pv ON pv.id                 = oi.product_variant_id
    JOIN products         p  ON p.id                  = pv.product_id
    WHERE o.customer_id  IS NOT NULL
      AND p.category_id  IS NOT NULL
    GROUP BY o.customer_id
)

-- Top 10
SELECT
    m.customer_id,
    ROUND(m.faturamento_total::numeric, 2) AS faturamento_total,
    m.frequencia,
    ROUND(m.ticket_medio::numeric, 2)      AS ticket_medio,
    d.qtd_categorias
FROM metricas_cliente     m
JOIN diversidade_cliente  d ON d.customer_id = m.customer_id
WHERE d.qtd_categorias >= 13
ORDER BY m.ticket_medio DESC, m.customer_id ASC
LIMIT 10;

-- Categoria que concentra a MAIOR quantidade total de itens comprados
-- considerando EXCLUSIVAMENTE os 10 clientes acima.

WITH metricas_cliente AS (
    SELECT
        customer_id,
        SUM(total) / COUNT(DISTINCT id) AS ticket_medio
    FROM orders
    WHERE customer_id IS NOT NULL
    GROUP BY customer_id
),

diversidade_cliente AS (
    SELECT
        o.customer_id,
        COUNT(DISTINCT p.category_id) AS qtd_categorias
    FROM orders o
    JOIN order_items      oi ON oi.order_id = o.id
    JOIN product_variants pv ON pv.id       = oi.product_variant_id
    JOIN products         p  ON p.id        = pv.product_id
    WHERE o.customer_id IS NOT NULL
      AND p.category_id IS NOT NULL
    GROUP BY o.customer_id
),

top_10_fieis AS (
    SELECT m.customer_id
    FROM metricas_cliente    m
    JOIN diversidade_cliente d ON d.customer_id = m.customer_id
    WHERE d.qtd_categorias >= 13
    ORDER BY m.ticket_medio DESC, m.customer_id ASC
    LIMIT 10
)

SELECT
    c.id             AS category_id,
    c.name           AS categoria,
    SUM(oi.quantity) AS total_itens_comprados
FROM top_10_fieis     t
JOIN orders           o  ON o.customer_id        = t.customer_id
JOIN order_items      oi ON oi.order_id          = o.id
JOIN product_variants pv ON pv.id                = oi.product_variant_id
JOIN products         p  ON p.id                 = pv.product_id
JOIN categories       c  ON c.id                 = p.category_id
GROUP BY c.id, c.name
ORDER BY total_itens_comprados DESC;