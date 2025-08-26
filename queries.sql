-- queries.sql - sample analytics

-- 1) Monthly sales totals
SELECT d.year, d.month, SUM(f.sales_amount) as month_sales
FROM fact_sales f
JOIN dim_date d ON f.date_id = d.date_id
GROUP BY d.year, d.month
ORDER BY d.year, d.month;

-- 2) Top 10 products by sales
SELECT p.product_name, SUM(f.sales_amount) as total_sales, SUM(f.quantity) as total_qty
FROM fact_sales f JOIN dim_product p ON f.product_id = p.product_id
GROUP BY p.product_name
ORDER BY total_sales DESC
LIMIT 10;

-- 3) Sales by region
SELECT s.region, SUM(f.sales_amount) as region_sales
FROM fact_sales f JOIN dim_store s ON f.store_id = s.store_id
GROUP BY s.region
ORDER BY region_sales DESC;

-- 4) Average order value (AOV)
SELECT AVG(f.sales_amount) as avg_order_value
FROM fact_sales f
WHERE f.sales_amount IS NOT NULL;

-- 5) Repeat customers - number of orders and total spent
SELECT c.customer_name, COUNT(*) as orders_count, SUM(f.sales_amount) as total_spent
FROM fact_sales f JOIN dim_customer c ON f.customer_id = c.customer_id
GROUP BY c.customer_name
ORDER BY orders_count DESC
LIMIT 20;
