-- PostgreSQL 14+
DROP SCHEMA IF EXISTS scm2 CASCADE;
CREATE SCHEMA scm2;
SET search_path TO scm2;
CREATE TABLE dim_date (date_key date PRIMARY KEY, year int, quarter text, month_num int, month_name text, year_month text);
CREATE TABLE dim_product (product_id int PRIMARY KEY, product_name text, brand_line text, category text, pack_size text, unit_cost numeric(12,2), unit_price numeric(12,2));
CREATE TABLE dim_plant (plant_id int PRIMARY KEY, plant_name text);
CREATE TABLE dim_warehouse (warehouse_id int PRIMARY KEY, warehouse_name text, region text);
CREATE TABLE dim_customer (customer_id int PRIMARY KEY, customer_name text, customer_region text, channel text);
CREATE TABLE fact_sales_orders (order_line_id int PRIMARY KEY, order_date date REFERENCES dim_date, product_id int REFERENCES dim_product,
  warehouse_id int REFERENCES dim_warehouse, customer_id int REFERENCES dim_customer, qty_ordered int CHECK (qty_ordered>0),
  qty_shipped int CHECK (qty_shipped BETWEEN 0 AND qty_ordered), unit_price numeric(12,2), unit_cost numeric(12,2), ship_mode text,
  promised_date date, delivered_date date, delay_reason text, freight_cost numeric(12,2));
CREATE TABLE fact_production (batch_id int PRIMARY KEY, plan_date date REFERENCES dim_date, product_id int REFERENCES dim_product,
  warehouse_id int REFERENCES dim_warehouse, plant_id int REFERENCES dim_plant, planned_qty int CHECK (planned_qty>0), actual_qty int,
  due_date date, completion_date date, variance_reason text);
CREATE TABLE fact_inventory_daily (snapshot_date date REFERENCES dim_date, product_id int REFERENCES dim_product,
  warehouse_id int REFERENCES dim_warehouse, on_hand_qty int CHECK (on_hand_qty>=0), safety_stock_qty int,
  avg_daily_demand_28d numeric(12,2), inventory_value numeric(14,2), PRIMARY KEY (snapshot_date,product_id,warehouse_id));
CREATE TABLE fact_forecast (forecast_month date REFERENCES dim_date, product_id int REFERENCES dim_product, warehouse_id int REFERENCES dim_warehouse, forecast_qty int);
CREATE TABLE fact_production_plan (forecast_month date REFERENCES dim_date, product_id int REFERENCES dim_product, warehouse_id int REFERENCES dim_warehouse,
  forecast_qty int, on_hand_qty int, safety_stock_qty int, open_production_qty int, suggested_production_qty int);
CREATE INDEX ix_sales_date ON fact_sales_orders(order_date);
CREATE INDEX ix_sales_pw ON fact_sales_orders(product_id,warehouse_id);
