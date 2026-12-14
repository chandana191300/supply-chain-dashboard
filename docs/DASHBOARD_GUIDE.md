# Open and finish the dashboard (Power BI Desktop, Windows)

1. Extract the ZIP to `C:\` so you get `C:\SupplyChain_v5`.
2. If listed under File > Options > Preview features, enable the Power BI Project (.pbip) option and restart.
3. Open `C:\SupplyChain_v5\powerbi\SupplyChain.pbip`.
4. Different folder? Transform data > Edit parameters > DataFolder (must point to `data\clean`).
5. Click **Refresh**. Charts are empty until then.
6. Optional: View > Themes > Browse > `theme.json`.
7. Compare unfiltered cards with `reference_values.md`.
8. Tidy sorting, titles and number units. Sort month charts by year_month ascending. Save as `.pbix`.

## Command Center page (the sidebar style)
1. Open the first page, **Command Center**. Click an empty area of the canvas.
2. Format pane > Canvas background > Image: choose `powerbi\backgrounds\command_center.png`. Set Image fit = **Fit** and Transparency = **0%**.
3. Panel titles, sidebar and card boxes come from this image, so keep the canvas at 1280 x 720 and View > Fit to page. If values are clipped, resize the visual or reduce font size.
4. Slicers: set style to Dropdown, and switch the slicer header on so Year, Category and Region are labelled.
5. Late rate and demand charts: sort by year_month ascending. Attainment: add a constant line at 95% (Analytics pane).
6. Warehouse table: sort by Cover Ratio ascending; turn totals off.
7. Optional extras: page-navigation buttons in the sidebar (Insert > Buttons > Navigator), and a text box for stockout/low alerts.

Card comparisons use the latest sales month in the filter versus the prior month and the same month last year. Check them against `interactive_dashboard.html` (unfiltered).
The HTML file is a browser prototype of the target look. Power BI will not match it pixel for pixel (fonts, status pills, shading and side figures differ).

## If something fails
The project files were generated without Power BI Desktop, so test them early.
- **One visual shows an error:** delete and re-create it using `PAGE_LAYOUT.md`.
- **Report will not load:** copy the whole folder as a backup, then replace the contents of `powerbi\SupplyChain.Report\report.json` with those of `powerbi\fallback_blank_report.json`. Build visuals from `PAGE_LAYOUT.md`.
- **Whole project will not open:** start a new report; load all 10 CSVs from data\clean (keep table names); check date types; mark dim_date as date table on date_key; turn off Auto date/time; create `relationships.md`; add measures from `dax_measures.dax` to fact_sales_orders (paste from the measure name, set the format).

## Notes on filters
- Production suggestion is for November only; keep Year unfiltered or 2026 on that page.
- Choosing a year with no data for a measure shows blanks (for example, 2027 has forecast only).

## Make it truly SQL-backed
1. Run `sql/run_all.sql` in PostgreSQL.
2. For each of the 10 queries, open Advanced Editor and use (changing the table name):

       let
           Source = PostgreSQL.Database("localhost", "supplychain"),
           Data = Source{[Schema="scm2", Item="fact_sales_orders"]}[Data]
       in
           Data

3. Keep query names, check column types, Close & Apply, recheck the cards. Until you do this, Power BI reads CSV files.
