-- name: kpi
SELECT ROUND(SUM(revenue)/1e5, 1) AS revenue_lakh, COUNT(DISTINCT invoice_no) AS orders,
       COUNT(DISTINCT customer_id) AS customers,
       ROUND(SUM(revenue)/COUNT(DISTINCT invoice_no), 0) AS avg_order_value
FROM sales_clean;

-- name: repeat_customers
-- Customers who bought on 2 or more different invoices
WITH o AS (SELECT customer_id, COUNT(DISTINCT invoice_no) AS orders FROM sales_clean GROUP BY customer_id)
SELECT COUNT(*) AS customers, SUM(CASE WHEN orders >= 2 THEN 1 ELSE 0 END) AS repeat_customers,
       ROUND(100.0*SUM(CASE WHEN orders >= 2 THEN 1 ELSE 0 END)/COUNT(*), 1) AS repeat_pct
FROM o;

-- name: monthly_revenue
-- CTE plus LAG for month on month growth
WITH m AS (SELECT month, SUM(revenue) AS rev FROM sales_clean GROUP BY month)
SELECT month, ROUND(rev/1e5, 1) AS revenue_lakh,
       ROUND(100.0*(rev - LAG(rev) OVER (ORDER BY month))/LAG(rev) OVER (ORDER BY month), 1) AS mom_growth_pct
FROM m ORDER BY month;

-- name: category_revenue
SELECT category, ROUND(SUM(revenue)/1e5, 1) AS revenue_lakh,
       ROUND(100.0*SUM(revenue)/(SELECT SUM(revenue) FROM sales_clean), 1) AS share_pct,
       COUNT(DISTINCT invoice_no) AS orders
FROM sales_clean GROUP BY category ORDER BY revenue_lakh DESC;

-- name: top_products_per_category
-- RANK inside each category
WITH p AS (SELECT category, product_name, SUM(revenue) AS rev FROM sales_clean GROUP BY category, product_name),
r AS (SELECT *, RANK() OVER (PARTITION BY category ORDER BY rev DESC) AS rnk FROM p)
SELECT category, product_name, ROUND(rev/1e3, 0) AS revenue_thousand, rnk FROM r WHERE rnk <= 3 ORDER BY category, rnk;

-- name: cohort_retention
-- Of the customers who first bought in a month, how many came back 1, 2, 3 months later?
WITH f AS (SELECT customer_id, MIN(month) AS cohort FROM sales_clean GROUP BY customer_id),
a AS (SELECT DISTINCT customer_id, month FROM sales_clean),
x AS (SELECT f.cohort, a.customer_id,
        (CAST(substr(a.month,1,4) AS INT)*12 + CAST(substr(a.month,6,2) AS INT)) -
        (CAST(substr(f.cohort,1,4) AS INT)*12 + CAST(substr(f.cohort,6,2) AS INT)) AS idx
      FROM a JOIN f ON a.customer_id = f.customer_id)
SELECT cohort, COUNT(DISTINCT CASE WHEN idx=0 THEN customer_id END) AS new_customers,
       ROUND(100.0*COUNT(DISTINCT CASE WHEN idx=1 THEN customer_id END)/COUNT(DISTINCT CASE WHEN idx=0 THEN customer_id END), 1) AS month1_pct,
       ROUND(100.0*COUNT(DISTINCT CASE WHEN idx=2 THEN customer_id END)/COUNT(DISTINCT CASE WHEN idx=0 THEN customer_id END), 1) AS month2_pct,
       ROUND(100.0*COUNT(DISTINCT CASE WHEN idx=3 THEN customer_id END)/COUNT(DISTINCT CASE WHEN idx=0 THEN customer_id END), 1) AS month3_pct
FROM x GROUP BY cohort ORDER BY cohort;

-- name: segment_summary
SELECT segment, COUNT(*) AS customers, ROUND(AVG(recency_days), 0) AS avg_recency_days,
       ROUND(AVG(frequency), 1) AS avg_orders, ROUND(SUM(monetary)/1e5, 1) AS revenue_lakh,
       ROUND(100.0*SUM(monetary)/(SELECT SUM(monetary) FROM rfm), 1) AS revenue_share_pct
FROM rfm GROUP BY segment ORDER BY revenue_lakh DESC;

-- name: city_revenue
SELECT city, ROUND(SUM(revenue)/1e5, 1) AS revenue_lakh, COUNT(DISTINCT customer_id) AS customers,
       ROUND(SUM(revenue)/COUNT(DISTINCT customer_id), 0) AS revenue_per_customer
FROM sales_clean GROUP BY city ORDER BY revenue_lakh DESC;
