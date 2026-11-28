# Supply Chain Analytics Dashboard: Beverage Operations
Excel -> SQL (PostgreSQL) -> Power BI + DAX, with Python demand forecasting.

**All data is synthetic and product names are made up. Not affiliated with or sourced from PepsiCo or any company.**
History: 1 Jan 2025 to 31 Oct 2026. Forecast: Nov 2026 to Jan 2027. Units are cases.

## Status
| Part | State |
|---|---|
| Data, cleaning, forecast | Run in Python |
| SQL and 6 quality checks | Run and passing on PostgreSQL 16 |
| Headline KPIs | SQL and pandas checked |
| Excel formulas | Recalculated in LibreOffice (not tested in Microsoft Excel) |
| Power BI model, 46 DAX measures, 6 pages with visuals | Generated as project files. **Not tested in Power BI Desktop** |

Start with `docs/DASHBOARD_GUIDE.md`.

## Re-run (optional)
Needs Python with numpy, pandas, matplotlib, openpyxl. Run scripts 01 to 05 in order.
For SQL, from this folder: `createdb supplychain` then `psql -d supplychain -f sql/run_all.sql` (drops and recreates schema `scm2`; PostgreSQL syntax only).

Browser prototype of the target interface: `docs/interactive_dashboard.html` (open by double-clicking; works offline).
