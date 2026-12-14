"""Embeds aggregated data into a self-contained browser dashboard."""
from pathlib import Path
import json, pandas as pd
R=Path(__file__).resolve().parent.parent; rd=lambda n:pd.read_csv(R/"data/clean"/f"{n}.csv")
s,i,p,pl=map(rd,["fact_sales_orders","fact_inventory_daily","fact_production","fact_production_plan"])
rec=lambda d:json.loads(d.to_json(orient="records"))
sh=s.delivered_date.notna(); late=sh&(s.delivered_date>s.promised_date)
s=s.assign(m=s.order_date.str[:7],p=s.product_id,w=s.warehouse_id,lines=1,ord=s.qty_ordered,ship=s.qty_shipped,shipments=sh.astype(int),late=late.astype(int),
 otif=(sh&~late&(s.qty_shipped==s.qty_ordered)).astype(int),ddays=(pd.to_datetime(s.delivered_date)-pd.to_datetime(s.order_date)).dt.days.fillna(0),lost=(s.qty_ordered-s.qty_shipped)*s.unit_price)
g=s.groupby(["m","p","w"])[["lines","ord","ship","shipments","late","otif","ddays","lost"]].sum().reset_index()
why=s[late].groupby(["m","p","w","delay_reason"]).size()
sales=rec(g)
reason_map={}
for (m,pid,wid,reason),n in why.items(): reason_map.setdefault((m,pid,wid),{})[reason]=int(n)
for r in sales: r["why"]=reason_map.get((r["m"],r["p"],r["w"]),{})
i=i.assign(m=i.snapshot_date.str[:7],p=i.product_id,w=i.warehouse_id,zero=(i.on_hand_qty==0).astype(int)).sort_values("snapshot_date")
inv=i.groupby(["m","p","w"]).agg(zero=("zero","sum"),days=("zero","size"),stock=("on_hand_qty","last"),safety=("safety_stock_qty","last")).reset_index()
p=p[p.actual_qty.notna()].assign(m=lambda x:x.plan_date.str[:7])
pr=p.groupby(["m","product_id","warehouse_id","plant_id"])[["planned_qty","actual_qty"]].sum().reset_index()
pr.columns=["m","p","w","plant","plan","act"]
plan=pl[["product_id","warehouse_id","forecast_qty","safety_stock_qty","on_hand_qty","open_production_qty","suggested_production_qty"]]; plan.columns=["p","w","forecast","safety","stock","open","make"]
data=dict(sales=sales,inv=rec(inv),production=rec(pr),plan=rec(plan),reasons=sorted(s[late].delay_reason.unique()),
 products=[dict(id=r.product_id,name=r.product_name,cat=r.category) for r in rd("dim_product").itertuples()],
 warehouses=[dict(id=r.warehouse_id,name=r.warehouse_name,region=r.region) for r in rd("dim_warehouse").itertuples()],
 plants=[dict(id=r.plant_id,name=r.plant_name) for r in rd("dim_plant").itertuples()])
html=(R/"scripts/dashboard_template.html").read_text().replace("/*DATA*/null",json.dumps(data,separators=(",",":")))
(R/"docs/interactive_dashboard.html").write_text(html,encoding="utf-8"); print(len(html)//1024,"KB")
