"""Same steps as the Excel / Power Query guide: drop blank rows, trim, fix casing, remove duplicates."""
from pathlib import Path
import pandas as pd
R=Path(__file__).resolve().parent.parent
df=pd.read_csv(R/"data/raw/sales_orders_raw.csv",dtype=str,keep_default_na=False)
log=[("Raw rows",len(df))]
n=len(df); df=df[df.order_line_id.str.strip()!=""]; log.append(("Blank rows removed",n-len(df)))
for c in df.columns: df[c]=df[c].str.strip()
df["ship_mode"]=df.ship_mode.str.capitalize()
df["delay_reason"]=df.delay_reason.str.capitalize()
n=len(df); df=df.drop_duplicates(); log.append(("Duplicate rows removed",n-len(df)))
assert df.order_line_id.is_unique
log.append(("Clean rows",len(df)))
df.to_csv(R/"data/clean/fact_sales_orders.csv",index=False)
pd.DataFrame(log,columns=["step","rows"]).to_csv(R/"excel/cleaning_log.csv",index=False)
for a,b in log: print(a,b)
