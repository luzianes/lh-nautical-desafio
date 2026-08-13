-- Validação da carga
-- Soma das linhas de customers, orders, order_items e payments.

SELECT
    (SELECT COUNT(*) FROM customers)    AS customers,
    (SELECT COUNT(*) FROM orders)       AS orders,
    (SELECT COUNT(*) FROM order_items)  AS order_items,
    (SELECT COUNT(*) FROM payments)     AS payments,
      (SELECT COUNT(*) FROM customers)
    + (SELECT COUNT(*) FROM orders)
    + (SELECT COUNT(*) FROM order_items)
    + (SELECT COUNT(*) FROM payments)   AS total_somado;


-- Contagem de todas as 24 tabelas, para conferir a carga completa

SELECT
    relname     AS tabela,
    n_live_tup  AS linhas
FROM pg_stat_user_tables
ORDER BY relname;