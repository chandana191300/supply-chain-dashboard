# Page layout
Use this to build or repair visuals by hand. Every page has Year, Region and Product slicers.

## Command Center
- **card**: Values = OTIF %
- **card**: Values = OTIF MoM
- **card**: Values = OTIF YoY
- **card**: Values = Order Fulfilment Rate %
- **card**: Values = Fulfilment MoM
- **card**: Values = Fulfilment YoY
- **card**: Values = Avg Delivery Days
- **card**: Values = Delivery Days MoM
- **card**: Values = Delivery Days YoY
- **card**: Values = Stockout Rate %
- **card**: Values = Stockout MoM
- **card**: Values = Stockout YoY
- **card**: Values = Production Attainment %
- **card**: Values = Attainment MoM
- **card**: Values = Attainment YoY
- **lineClusteredColumnComboChart**: Category = year_month; Y = Units Ordered; Y2 = Stockout Rate %
- **tableEx**: Values = warehouse_name, Inventory Level (Cases), Cover Level, Cover Ratio, Stock Status
- **clusteredBarChart**: Category = plant_name; Y = Production Attainment %
- **lineChart**: Category = year_month; Y = Late Delivery Rate %
- **clusteredBarChart**: Category = delay_reason; Y = Late Shipments

## Executive Overview
- **card**: Values = Total Sales
- **card**: Values = Inventory Level (Cases)
- **card**: Values = Order Fulfilment Rate %
- **card**: Values = On-Time Delivery %
- **card**: Values = Stockout Rate %
- **card**: Values = Production Variance %
- **clusteredColumnChart**: Category = year_month; Y = Total Sales
- **clusteredBarChart**: Category = region; Y = Total Sales
- **lineChart**: Category = year_month; Y = Order Fulfilment Rate %, On-Time Delivery %
- **clusteredBarChart**: Category = product_name; Y = Lost Sales

## Inventory Analysis
- **card**: Values = Inventory Level (Cases)
- **card**: Values = Inventory Value
- **card**: Values = Stockout Locations
- **card**: Values = Low Stock Locations
- **card**: Values = Excess Stock Locations
- **clusteredBarChart**: Category = product_name; Y = Inventory Level (Cases), Safety Stock (Cases)
- **lineChart**: Category = year_month; Y = Stockout Rate %
- **tableEx**: Values = product_name, warehouse_name, Inventory Level (Cases), Safety Stock (Cases), Days of Cover
- **clusteredColumnChart**: Category = warehouse_name; Y = Inventory Value

## Demand Analysis
- **card**: Values = Units Ordered
- **card**: Values = Demand YoY %
- **card**: Values = Total Sales
- **card**: Values = Forecast Demand
- **lineChart**: Category = year_month; Y = Units Ordered, Forecast Demand
- **clusteredBarChart**: Category = product_name; Y = Units Ordered
- **clusteredColumnChart**: Category = region; Y = Units Ordered
- **pivotTable**: Rows = product_name; Columns = region; Values = Units Ordered

## Delivery Analysis
- **card**: Values = On-Time Delivery %
- **card**: Values = OTIF %
- **card**: Values = Late Shipments
- **card**: Values = Avg Delay Days (Late Only)
- **card**: Values = Freight per Case
- **clusteredColumnChart**: Category = ship_mode; Y = On-Time Delivery %
- **clusteredBarChart**: Category = delay_reason; Y = Late Shipments
- **lineChart**: Category = year_month; Y = On-Time Delivery %
- **tableEx**: Values = warehouse_name, ship_mode, Shipments, On-Time Delivery %, Freight per Case

## Production and Planning
- **card**: Values = Planned Production
- **card**: Values = Actual Production
- **card**: Values = Production Variance %
- **card**: Values = Suggested Production (Nov)
- **clusteredColumnChart**: Category = year_month; Y = Planned Production, Actual Production
- **clusteredBarChart**: Category = plant_name; Y = Production Attainment %
- **tableEx**: Values = plant_name, variance_reason, Production Variance
- **tableEx**: Values = product_name, Plan Forecast (Nov), Plan Stock on Hand, Plan Open Production, Suggested Production (Nov)
