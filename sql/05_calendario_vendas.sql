
-- Dimensão de calendário e média real por dia da semana

WITH vendas_pos AS (
    -- Apenas o canal físico, na granularidade de dia
    SELECT
        created_at::date AS dia,
        total
    FROM orders
    WHERE channel = 'pos'
),

periodo AS (
    -- Limites reais do período observado
    SELECT MIN(dia) AS data_inicio,
           MAX(dia) AS data_fim
    FROM vendas_pos
),

dim_calendario AS (
    -- DIMENSÃO DE DATAS: gera TODOS os dias do período, inclusive os
    -- dias em que não houve nenhuma venda registrada.
    -- ISODOW porque começa a semana na segunda-feira,
    -- evitando deslocamento no mapeamento dos nomes.
    SELECT
        d::date                     AS dia,
        EXTRACT(ISODOW FROM d)::int AS num_dia_semana,
        CASE EXTRACT(ISODOW FROM d)::int
            WHEN 1 THEN 'Segunda-feira'
            WHEN 2 THEN 'Terça-feira'
            WHEN 3 THEN 'Quarta-feira'
            WHEN 4 THEN 'Quinta-feira'
            WHEN 5 THEN 'Sexta-feira'
            WHEN 6 THEN 'Sábado'
            WHEN 7 THEN 'Domingo'
        END                         AS dia_semana
    FROM periodo p
    CROSS JOIN GENERATE_SERIES(p.data_inicio, p.data_fim, INTERVAL '1 day') AS d
),

vendas_diarias AS (
    -- Soma do valor de venda por dia
    SELECT dia, SUM(total) AS valor_venda
    FROM vendas_pos
    GROUP BY dia
),

calendario_vendas AS (
    SELECT
        c.dia,
        c.num_dia_semana,
        c.dia_semana,
        COALESCE(v.valor_venda, 0) AS valor_venda
    FROM dim_calendario  c
    LEFT JOIN vendas_diarias v ON v.dia = c.dia
)

SELECT
    dia_semana,
    COUNT(*)                                AS qtd_dias_calendario,
    COUNT(*) FILTER (WHERE valor_venda = 0) AS dias_sem_venda,
    ROUND(SUM(valor_venda)::numeric, 2)     AS faturamento_total,
    ROUND(AVG(valor_venda)::numeric, 2)     AS media_venda_por_dia
FROM calendario_vendas
GROUP BY dia_semana, num_dia_semana
ORDER BY media_venda_por_dia ASC;   

-- Comparação: método do estagiário x método corrigido

WITH vendas_pos AS (
    SELECT created_at::date AS dia, total
    FROM orders WHERE channel = 'pos'
),
periodo AS (SELECT MIN(dia) AS data_inicio, MAX(dia) AS data_fim FROM vendas_pos),
dim_calendario AS (
    SELECT d::date AS dia,
           EXTRACT(ISODOW FROM d)::int AS num_dia_semana,
           CASE EXTRACT(ISODOW FROM d)::int
               WHEN 1 THEN 'Segunda-feira' WHEN 2 THEN 'Terça-feira'
               WHEN 3 THEN 'Quarta-feira'  WHEN 4 THEN 'Quinta-feira'
               WHEN 5 THEN 'Sexta-feira'   WHEN 6 THEN 'Sábado'
               WHEN 7 THEN 'Domingo' END   AS dia_semana
    FROM periodo p
    CROSS JOIN GENERATE_SERIES(p.data_inicio, p.data_fim, INTERVAL '1 day') AS d
),
vendas_diarias AS (
    SELECT dia, SUM(total) AS valor_venda FROM vendas_pos GROUP BY dia
),
calendario_vendas AS (
    SELECT c.dia, c.num_dia_semana, c.dia_semana,
           COALESCE(v.valor_venda, 0) AS valor_venda
    FROM dim_calendario c
    LEFT JOIN vendas_diarias v ON v.dia = c.dia
)
SELECT
    dia_semana,
    -- Método do estagiário: só dias com venda no denominador
    ROUND(AVG(valor_venda) FILTER (WHERE valor_venda > 0)::numeric, 2)
        AS media_estagiario,
    -- Método corrigido: todos os dias do calendário
    ROUND(AVG(valor_venda)::numeric, 2)
        AS media_corrigida,
    ROUND((
        AVG(valor_venda) FILTER (WHERE valor_venda > 0) - AVG(valor_venda)
    )::numeric, 2) AS inflacao_absoluta
FROM calendario_vendas
GROUP BY dia_semana, num_dia_semana
ORDER BY media_corrigida ASC;