# Excel initial cleaning
Open `excel/sales_data_cleaning.xlsx`. `Raw_Data` holds the messy extract; `Cleaning_Log` counts the rows. The duplicate count there is a value from the script; the other counts are formulas.

Do the cleaning yourself in Power Query so you can explain it:
1. Click inside Raw_Data > Data > From Table/Range.
2. Remove any automatic "Changed Type" step for now.
3. Home > Remove Rows > Remove Blank Rows.
4. Select all columns > Transform > Format > Trim. If Trim changes a column type, set types in step 7.
5. ship_mode: Format > lowercase, then Capitalize Each Word.
6. delay_reason: Format > lowercase, then Capitalize Each Word, then replace with sentence case: "Vehicle Unavailable" -> "Vehicle unavailable", "Traffic Or Transit" -> "Traffic or transit", "Loading Delay" -> "Loading delay".
7. Select all columns > Home > Remove Rows > Remove Duplicates (do this after steps 4-6). Then set number and date types.
8. Close & Load. Expected result: **22,493 rows**.

The project loads `data/clean/fact_sales_orders.csv`, produced by `scripts/02_clean_data.py`, which applies the same logic.
