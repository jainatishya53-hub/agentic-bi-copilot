SELECT
    CAST(DATE_FORMAT(order_date, '%Y-%m-01') AS DATE) AS month,
    COUNT(*) AS total_orders,
    SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END) AS cancelled_orders,
    ROUND(
        (
            SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END) * 100.0
        ) / NULLIF(COUNT(*), 0),
        2
    ) AS cancellation_rate_pct
FROM orders
WHERE order_date >= DATE '2026-02-01'
  AND order_date < DATE '2026-08-01'
GROUP BY
    CAST(DATE_FORMAT(order_date, '%Y-%m-01') AS DATE)
ORDER BY
    month
LIMIT 500;