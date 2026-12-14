SET search_path TO scm2;
\echo '--- Headline KPIs'
SELECT ROUND(SUM(sales_amount)/1e7,2) AS total_sales_cr,
 ROUND(100.0*SUM(qty_shipped)/SUM(qty_ordered),2) AS order_fulfilment_pct,
 ROUND(100.0*AVG(on_time_flag),2) AS on_time_delivery_pct,
 (SELECT ROUND(100.0*AVG((on_hand_qty=0)::int),2) FROM fact_inventory_daily) AS stockout_rate_pct,
 (SELECT ROUND(100.0*SUM(actual_qty-planned_qty)/SUM(planned_qty),2) FROM vw_production_variance) AS production_variance_pct
FROM vw_delivery;

\echo '--- INVENTORY 1. Current stock by product'
SELECT product_name, SUM(on_hand_qty) AS total_stock, ROUND(SUM(inventory_value)/1e5,1) AS value_lakh FROM vw_stock_status GROUP BY 1 ORDER BY 2 DESC;
\echo '--- INVENTORY 2. Shortage and excess list'
SELECT product_name, warehouse_name, on_hand_qty, safety_stock_qty, days_of_cover, stock_status FROM vw_stock_status WHERE stock_status<>'Healthy' ORDER BY stock_status, days_of_cover;

\echo '--- DEMAND 1. Top products by units demanded (RANK)'
SELECT RANK() OVER (ORDER BY SUM(qty_ordered) DESC) AS rnk, p.product_name, SUM(qty_ordered) AS units_demanded
FROM fact_sales_orders s JOIN dim_product p USING (product_id) GROUP BY p.product_name ORDER BY rnk;
\echo '--- DEMAND 2. Region comparison'
SELECT w.region, COUNT(*) AS order_lines, SUM(qty_ordered) AS units_demanded, ROUND(SUM(sales_amount)/1e7,2) AS sales_cr
FROM vw_delivery d JOIN dim_warehouse w USING (warehouse_id) GROUP BY 1 ORDER BY 3 DESC;
\echo '--- DEMAND 3. Monthly trend (CTE + LAG)'
WITH m AS (SELECT date_trunc('month',order_date)::date AS month, SUM(qty_ordered) AS units FROM fact_sales_orders GROUP BY 1)
SELECT month, units, ROUND(100.0*(units::numeric/NULLIF(LAG(units) OVER (ORDER BY month),0)-1),1) AS mom_pct FROM m ORDER BY month;

\echo '--- DELIVERY 1. Performance by transport mode'
SELECT ship_mode, COUNT(delivered_date) AS shipments, ROUND(100.0*AVG(on_time_flag),1) AS on_time_pct,
 ROUND(SUM(freight_cost)/NULLIF(SUM(qty_shipped),0),2) AS freight_per_case FROM vw_delivery GROUP BY 1 ORDER BY 3 DESC;
\echo '--- DELIVERY 2. Delay reasons'
SELECT delay_reason, COUNT(*) AS late_shipments, ROUND(AVG(delay_days),1) AS avg_delay_days,
 ROUND(100.0*COUNT(*)/SUM(COUNT(*)) OVER (),1) AS share_pct FROM vw_delivery WHERE delay_days>0 GROUP BY 1 ORDER BY 2 DESC;

\echo '--- PRODUCTION 1. Plan vs actual by plant'
SELECT plant_name, SUM(planned_qty) AS planned, SUM(actual_qty) AS actual, SUM(variance_qty) AS variance,
 ROUND(100.0*SUM(actual_qty)/SUM(planned_qty),2) AS attainment_pct FROM vw_production_variance GROUP BY 1 ORDER BY 5;
\echo '--- PRODUCTION 2. Shortfall by reason'
SELECT COALESCE(variance_reason,'Minor / not recorded') AS reason, -SUM(variance_qty) AS cases_short FROM vw_production_variance WHERE variance_qty<0 GROUP BY 1 ORDER BY 2 DESC;
\echo '--- PLANNING. Suggested November production'
SELECT p.product_name, SUM(forecast_qty) AS forecast, SUM(on_hand_qty) AS on_hand, SUM(safety_stock_qty) AS safety,
 SUM(open_production_qty) AS open_production, SUM(suggested_production_qty) AS suggested_production
FROM fact_production_plan f JOIN dim_product p USING (product_id) GROUP BY 1 ORDER BY 6 DESC;
