# How it was built

| Step | What was done | File |
|---|---|---|
| 1. Questions | How much to produce? What stock exists? What sells where? Are deliveries on time? Where are shortages or excess? | this file |
| 2. Dataset | Daily simulation: 12 products, 4 warehouses, 3 plants, 160 customers. Orders reduce stock. Weekly production plans replenish it. Actual output depends on plant efficiency and disruptions. Demand has summer and festive peaks. | scripts/01 |
| 3. Cleaning | Raw sales extract with deliberately added blank rows, duplicates, extra spaces and mixed casing | scripts/02, excel/ |
| 4. Forecasting | Compared 4 methods; chose on Feb-Jul 2026, tested on Aug-Oct 2026 | scripts/03, docs/forecast_results.md |
| 5. Production suggestion | max(0, Nov forecast + safety stock - stock on hand - open production), per product and warehouse | scripts/03 |
| 6. SQL | Tables with constraints, 6 checks, 3 views, analysis queries (CTE, LAG, RANK, window totals) | sql/ |
| 7. Power BI | Star schema with 5 dimension and 5 fact tables, 17 relationships, 46 measures, 6 pages | scripts/04, powerbi/ |
| 8. Validation | KPIs recalculated in pandas and compared with SQL | scripts/05 |

## KPI definitions
- **Total sales:** shipped cases x unit price
- **Inventory level:** closing cases on the latest date in the filter
- **Order fulfilment rate:** cases shipped / cases ordered
- **On-time delivery:** shipments delivered by promised date / all shipments
- **OTIF:** on-time and complete lines / all lines
- **Stockout rate:** product-warehouse-days closing at zero stock / all product-warehouse-days
- **Production variance %:** (actual - planned) / planned, completed batches only
- **Low stock:** above zero, at or below safety stock
- **Excess:** above safety stock and over 20 days of recent demand (an assumed threshold)

## Limitations
- Synthetic data. Findings reflect the simulation's assumptions.
- Unshipped cases are lost sales; no backorders or returns.
- Plant capacity, raw materials, shelf life and batch sizes are not modelled. The production suggestion is a simple rule, not an optimised plan.
- The suggestion covers November against stock at 31 Oct; it assumes all open production arrives in time and ignores lead-time timing.
- Safety stock is trailing average demand x assumed cover days, not a statistical service-level calculation.
- Monthly forecasts show only at month level. Do not compare them with part-month data.
- Forecasts and the suggestion are loaded from CSV; they update only when the Python script is re-run.
