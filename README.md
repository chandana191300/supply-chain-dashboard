# Supply Chain Analytics Dashboard

Personal project, AI-assisted. All data is synthetic and product names are made up.

- 6-page Power BI dashboard with DAX measures
- PostgreSQL scripts for data checks and analysis
- Python data cleaning and demand forecasting
- Browser demo (docs/index.html): a separate HTML version, not the Power BI report

## Run
Open powerbi/SupplyChain.pbip in Power BI Desktop and refresh.
For CSV mode, set the DataFolder parameter to your data/clean folder.
If using PostgreSQL, run sql/run_all.sql and update the connection details.
Warning: this script deletes and rebuilds the scm2 schema.
