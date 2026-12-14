SET search_path TO scm2;
CREATE VIEW vw_stock_status AS
SELECT p.product_name, w.warehouse_name, w.region, i.on_hand_qty, i.safety_stock_qty, i.inventory_value,
  ROUND(i.on_hand_qty/NULLIF(i.avg_daily_demand_28d,0),1) AS days_of_cover,
  CASE WHEN i.on_hand_qty=0 THEN 'Stockout'
       WHEN i.on_hand_qty<=i.safety_stock_qty THEN 'Low stock'
       WHEN i.on_hand_qty>20*i.avg_daily_demand_28d THEN 'Excess'
       ELSE 'Healthy' END AS stock_status
FROM fact_inventory_daily i JOIN dim_product p USING (product_id) JOIN dim_warehouse w USING (warehouse_id)
WHERE i.snapshot_date=(SELECT MAX(snapshot_date) FROM fact_inventory_daily);

CREATE VIEW vw_delivery AS
SELECT *, qty_shipped*unit_price AS sales_amount, (qty_ordered-qty_shipped)*unit_price AS lost_sales,
  (delivered_date<=promised_date)::int AS on_time_flag,   -- NULL when nothing shipped
  GREATEST(delivered_date-promised_date,0) AS delay_days
FROM fact_sales_orders;

CREATE VIEW vw_production_variance AS
SELECT f.*, p.plant_name, f.actual_qty-f.planned_qty AS variance_qty,
  ROUND(100.0*f.actual_qty/f.planned_qty,2) AS attainment_pct
FROM fact_production f JOIN dim_plant p USING (plant_id) WHERE f.actual_qty IS NOT NULL;
