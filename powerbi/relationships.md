| Many side | One side |
|---|---|
| fact_sales_orders[order_date] | dim_date[date_key] |
| fact_sales_orders[product_id] | dim_product[product_id] |
| fact_sales_orders[warehouse_id] | dim_warehouse[warehouse_id] |
| fact_production[plan_date] | dim_date[date_key] |
| fact_production[product_id] | dim_product[product_id] |
| fact_production[warehouse_id] | dim_warehouse[warehouse_id] |
| fact_inventory_daily[snapshot_date] | dim_date[date_key] |
| fact_inventory_daily[product_id] | dim_product[product_id] |
| fact_inventory_daily[warehouse_id] | dim_warehouse[warehouse_id] |
| fact_forecast[forecast_month] | dim_date[date_key] |
| fact_forecast[product_id] | dim_product[product_id] |
| fact_forecast[warehouse_id] | dim_warehouse[warehouse_id] |
| fact_production_plan[forecast_month] | dim_date[date_key] |
| fact_production_plan[product_id] | dim_product[product_id] |
| fact_production_plan[warehouse_id] | dim_warehouse[warehouse_id] |
| fact_sales_orders[customer_id] | dim_customer[customer_id] |
| fact_production[plant_id] | dim_plant[plant_id] |

All many-to-one, single direction.
