USE medistock;

-- 1. Top medicines by total demand
SELECT medicine_name, SUM(units_sold) AS total_units
FROM daily_medicine_sales
GROUP BY medicine_name
ORDER BY total_units DESC
LIMIT 10;

-- 2. Monthly demand by category
SELECT DATE_FORMAT(sale_date, '%Y-%m') AS sales_month, category,
       SUM(units_sold) AS units_sold
FROM daily_medicine_sales
GROUP BY sales_month, category
ORDER BY sales_month, category;

-- 3. Average daily demand and demand variability
SELECT medicine_id, medicine_name,
       AVG(units_sold) AS avg_daily_demand,
       STDDEV_POP(units_sold) AS demand_std_dev
FROM daily_medicine_sales
GROUP BY medicine_id, medicine_name;

-- 4. Daily sales value by supplier
SELECT supplier, SUM(sales_value_inr) AS sales_value_inr
FROM daily_medicine_sales
GROUP BY supplier
ORDER BY sales_value_inr DESC;

-- 5. Latest stock snapshot per medicine (MySQL 8+)
WITH ranked_stock AS (
  SELECT *, ROW_NUMBER() OVER (PARTITION BY medicine_id ORDER BY snapshot_date DESC) AS rn
  FROM daily_inventory_snapshot
)
SELECT medicine_id, closing_stock_units, snapshot_date
FROM ranked_stock
WHERE rn = 1;
