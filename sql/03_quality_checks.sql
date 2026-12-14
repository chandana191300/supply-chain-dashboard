-- Every row should show 0.
SET search_path TO scm2;
SELECT 'delivered before ordered' AS check_name, COUNT(*) AS bad_rows FROM fact_sales_orders WHERE delivered_date < order_date
UNION ALL SELECT 'shipment and delivery date mismatch', COUNT(*) FROM fact_sales_orders WHERE (qty_shipped>0) <> (delivered_date IS NOT NULL)
UNION ALL SELECT 'late delivery without reason', COUNT(*) FROM fact_sales_orders WHERE delivered_date > promised_date AND delay_reason IS NULL
UNION ALL SELECT 'ship mode not standardised', COUNT(*) FROM fact_sales_orders WHERE ship_mode NOT IN ('Road','Rail','Express')
UNION ALL SELECT 'production completed before planned', COUNT(*) FROM fact_production WHERE completion_date < plan_date
UNION ALL SELECT 'stock does not reconcile day to day', COUNT(*) FROM (
   SELECT *, LAG(on_hand_qty) OVER (PARTITION BY product_id,warehouse_id ORDER BY snapshot_date) AS prev FROM fact_inventory_daily) i
 LEFT JOIN (SELECT completion_date d, product_id, warehouse_id, SUM(actual_qty) q FROM fact_production GROUP BY 1,2,3) r
   ON r.d=i.snapshot_date AND r.product_id=i.product_id AND r.warehouse_id=i.warehouse_id
 LEFT JOIN (SELECT order_date d, product_id, warehouse_id, SUM(qty_shipped) q FROM fact_sales_orders GROUP BY 1,2,3) o
   ON o.d=i.snapshot_date AND o.product_id=i.product_id AND o.warehouse_id=i.warehouse_id
 WHERE i.prev IS NOT NULL AND i.on_hand_qty <> i.prev + COALESCE(r.q,0) - COALESCE(o.q,0);
