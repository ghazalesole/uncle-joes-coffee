-- Keep keys from both sides so a missing group cannot quietly disappear.
WITH actual AS (
    SELECT day, store, COUNT(*) AS order_count, SUM(sales_cents) AS sales_cents
    FROM orders
    GROUP BY day, store
),
store_days AS (
    SELECT day, store FROM actual
    UNION
    SELECT day, store FROM closing_report
)
SELECT k.day, k.store,
       a.order_count AS actual_orders, c.order_count AS expected_orders,
       a.sales_cents AS actual_cents, c.sales_cents AS expected_cents,
       CASE
           WHEN c.day IS NULL THEN 'NO CLOSING REPORT'
           WHEN a.day IS NULL THEN 'NO ORDERS'
           WHEN a.order_count = c.order_count AND a.sales_cents = c.sales_cents THEN 'PASS'
           ELSE 'MISMATCH'
       END AS status
FROM store_days AS k
LEFT JOIN actual AS a USING (day, store)
LEFT JOIN closing_report AS c USING (day, store)
ORDER BY k.day, k.store;
