"""Monthly demand forecast per product x warehouse. Method chosen on Feb-Jul 2026, reported on Aug-Oct 2026 (unseen)."""
from pathlib import Path
import numpy as np, pandas as pd
R=Path(__file__).resolve().parent.parent; C=R/"data/clean"
s=pd.read_csv(C/"fact_sales_orders.csv",parse_dates=["order_date"])
m=s.groupby([s.order_date.dt.to_period("M"),"product_id","warehouse_id"]).qty_ordered.sum().unstack([1,2]).sort_index()
assert len(m)==22 and not m.isna().any().any()
def X(idx):
    t=np.asarray(idx,float); a=2*np.pi*(t%12)/12
    return np.column_stack([np.ones_like(t),t/12,np.sin(a),np.cos(a),np.sin(2*a),np.cos(2*a)])
def naive(y,h): return np.repeat(y[-1],h)
def moving_avg(y,h): return np.repeat(y[-3:].mean(),h)
def seasonal_naive(y,h):
    g=y[-3:].sum()/y[-15:-12].sum() if len(y)>=15 else 1.0
    return np.array([y[len(y)+i-12]*g for i in range(h)])
def seasonal_regression(y,h):
    A=X(range(len(y))); pen=np.diag([0,.1,.1,.1,.1,.1])
    b=np.linalg.solve(A.T@A+pen,A.T@y)
    return np.clip(X(range(len(y),len(y)+h))@b,0,None)
METHODS={"Naive":naive,"3-month moving average":moving_avg,"Seasonal naive with growth":seasonal_naive,"Seasonal ridge regression":seasonal_regression}
def wape(f,months):   # one-month-ahead rolling backtest
    err=tot=0
    for t in months:
        for col in m.columns:
            y=m[col].values.astype(float)
            err+=abs(f(y[:t],1)[0]-y[t]); tot+=y[t]
    return err/tot
sel={k:wape(f,range(13,19)) for k,f in METHODS.items()}
test={k:wape(f,range(19,22)) for k,f in METHODS.items()}
best=min(sel,key=sel.get)
rows=[]
for (pid,wid) in m.columns:
    fc=METHODS[best](m[(pid,wid)].values.astype(float),3)
    for month,v in zip(["2026-11-01","2026-12-01","2027-01-01"],fc): rows.append([month,pid,wid,int(round(v))])
f=pd.DataFrame(rows,columns=["forecast_month","product_id","warehouse_id","forecast_qty"]); f.to_csv(C/"fact_forecast.csv",index=False)
# November production suggestion = forecast + safety stock - stock on hand - production still open
inv=pd.read_csv(C/"fact_inventory_daily.csv"); inv=inv[inv.snapshot_date==inv.snapshot_date.max()]
p=pd.read_csv(C/"fact_production.csv")
open_=p[p.actual_qty.isna()].groupby(["product_id","warehouse_id"]).planned_qty.sum().rename("open_production_qty")
r=f[f.forecast_month=="2026-11-01"].merge(inv[["product_id","warehouse_id","on_hand_qty","safety_stock_qty"]]).join(open_,on=["product_id","warehouse_id"])
r["open_production_qty"]=r.open_production_qty.fillna(0).astype(int)
r["suggested_production_qty"]=(r.forecast_qty+r.safety_stock_qty-r.on_hand_qty-r.open_production_qty).clip(lower=0).astype(int)
r.to_csv(C/"fact_production_plan.csv",index=False)
txt="# Forecast backtest\nWAPE = total absolute error / total actual demand (lower is better). One month ahead, per product and warehouse.\n\n| Method | Selection (Feb-Jul 2026) | Test (Aug-Oct 2026) |\n|---|---|---|\n"
txt+="".join(f"| {k} | {sel[k]:.1%} | {test[k]:.1%} |\n" for k in METHODS)
txt+=f"\nChosen on the selection window: **{best}**. Its test WAPE is **{test[best]:.1%}**.\n\nCaveat: only 22 months of synthetic data. The generator has built-in seasonality, so this says nothing about accuracy on real demand.\n"
(R/"docs/forecast_results.md").write_text(txt); print(txt)
print("Nov forecast",f[f.forecast_month=="2026-11-01"].forecast_qty.sum(),"suggested production",r.suggested_production_qty.sum())
