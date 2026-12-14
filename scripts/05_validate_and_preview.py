"""Independent pandas KPIs (compare with Power BI cards), Excel workbook, and a layout preview."""
from pathlib import Path
import pandas as pd, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from openpyxl import Workbook
from openpyxl.styles import Font
R=Path(__file__).resolve().parent.parent; rd=lambda n:pd.read_csv(R/"data/clean"/f"{n}.csv")
s,p,i,pr,wh,pl=map(rd,["fact_sales_orders","fact_production","fact_inventory_daily","dim_product","dim_warehouse","fact_production_plan"])
sales=(s.qty_shipped*s.unit_price).sum(); sh=s.delivered_date.notna(); ot=sh&(s.delivered_date<=s.promised_date)
last=i[i.snapshot_date==i.snapshot_date.max()]; d=p[p.actual_qty.notna()]
low=(last.on_hand_qty>0)&(last.on_hand_qty<=last.safety_stock_qty); ex=(last.on_hand_qty>last.safety_stock_qty)&(last.on_hand_qty>20*last.avg_daily_demand_28d)
k={"Total Sales":f"{sales/1e7:.2f} Cr","Inventory Level (Cases)":f"{last.on_hand_qty.sum():,}","Order Fulfilment Rate %":f"{s.qty_shipped.sum()/s.qty_ordered.sum():.2%}",
"On-Time Delivery %":f"{ot.sum()/sh.sum():.2%}","Stockout Rate %":f"{(i.on_hand_qty==0).mean():.2%}","Production Variance %":f"{d.actual_qty.sum()/d.planned_qty.sum()-1:.2%}",
"OTIF %":f"{(ot&(s.qty_shipped==s.qty_ordered)).mean():.2%}","Stockout / Low / Excess Locations":f"{(last.on_hand_qty==0).sum()} / {low.sum()} / {ex.sum()}",
"Units Ordered":f"{s.qty_ordered.sum():,}","Suggested Production (Nov)":f"{pl.suggested_production_qty.sum():,}"}
(R/"docs/reference_values.md").write_text("# Expected values with no filters\nCalculated in pandas. 1 Cr = 10,000,000.\n\n| Measure | Value |\n|---|---|\n"+"".join(f"| {a} | {b} |\n" for a,b in k.items()))
for a,b in k.items(): print(a,"=",b)
# Excel workbook: raw data + cleaning log
raw=pd.read_csv(R/"data/raw/sales_orders_raw.csv",dtype=str,keep_default_na=False); log=dict(pd.read_csv(R/"excel/cleaning_log.csv").values)
wb=Workbook(); a=wb.active; a.title="Cleaning_Log"; n=len(raw)+1
for row in [["Check","Rows"],["Raw rows",f"=ROWS(Raw_Data!A2:A{n})"],["Blank rows",f"=COUNTBLANK(Raw_Data!A2:A{n})"],["Duplicate rows (found by script)",int(log["Duplicate rows removed"])],["Expected clean rows","=B2-B3-B4"]]: a.append(row)
a.column_dimensions["A"].width=36; a.column_dimensions["B"].width=14
b=wb.create_sheet("Raw_Data"); b.append(list(raw.columns))
for r in raw.itertuples(index=False): b.append([None if v=="" else v for v in r])
b.freeze_panes="A2"; b.auto_filter.ref=b.dimensions
for ws in (a,b):
    for c in ws[1]: c.font=Font(bold=True)
for c in "ABCDEFGHIJKLMN": b.column_dimensions[c].width=18
wb.save(R/"excel/sales_data_cleaning.xlsx")
# preview
s["m"]=s.order_date.str[:7]; fc=rd("fact_forecast")
fig,ax=plt.subplots(2,2,figsize=(16,9)); fig.suptitle("Layout preview made in Python, not a Power BI screenshot  |  synthetic data",fontsize=14)
x=last.groupby("product_id")[["on_hand_qty","safety_stock_qty"]].sum(); names=pr.set_index("product_id").product_name
ax[0,0].barh(names[x.index],x.on_hand_qty,color="#0B4F8A",label="On hand"); ax[0,0].scatter(x.safety_stock_qty,names[x.index],color="#E07B39",label="Safety stock",zorder=3); ax[0,0].legend(); ax[0,0].set_title("Inventory (31 Oct 2026)")
hist=s.groupby("m").qty_ordered.sum(); f=fc.groupby(fc.forecast_month.str[:7]).forecast_qty.sum()
ax[0,1].plot(list(hist.index),hist,color="#0B4F8A",label="Actual"); ax[0,1].plot(list(f.index),f,"--o",color="#E07B39",label="Forecast"); ax[0,1].legend(); ax[0,1].set_title("Demand (cases)"); ax[0,1].tick_params(axis="x",rotation=90,labelsize=8)
o=ot[sh].groupby(s[sh].ship_mode).mean()*100; bars=ax[1,0].bar(o.index,o,color="#0B4F8A"); ax[1,0].bar_label(bars,fmt="%.1f%%"); ax[1,0].set_ylim(0,105); ax[1,0].set_title("On-time delivery by mode")
g=d.merge(rd("dim_plant")).groupby("plant_name")[["planned_qty","actual_qty"]].sum()
g.rename(columns={"planned_qty":"Planned","actual_qty":"Actual"}).plot.bar(ax=ax[1,1],color=["#9CA3AF","#0B4F8A"],rot=0); ax[1,1].set_xlabel(""); ax[1,1].set_title("Production: planned vs actual")
plt.tight_layout(); fig.savefig(R/"docs/dashboard_layout_preview.png",dpi=110)
