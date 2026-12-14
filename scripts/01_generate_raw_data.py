"""Synthetic beverage supply chain (fixed seed). Writes clean dimension/fact files and a deliberately messy raw sales extract."""
import csv, random, calendar
from datetime import date, timedelta
from pathlib import Path
random.seed(7)
ROOT = Path(__file__).resolve().parent.parent; RAW = ROOT/"data/raw"; CLEAN = ROOT/"data/clean"
START, END, CAL_END = date(2025,1,1), date(2026,10,31), date(2027,1,31)
def write(path, header, rows):
    with open(path,"w",newline="") as f:
        w=csv.writer(f); w.writerow(header); w.writerows(rows)
    print(f"{path.name}: {len(rows):,} rows")
def span(a,b): return [a+timedelta(i) for i in range((b-a).days+1)]

write(CLEAN/"dim_date.csv",["date_key","year","quarter","month_num","month_name","year_month"],
 [[d,d.year,f"Q{(d.month-1)//3+1}",d.month,calendar.month_abbr[d.month],d.strftime("%Y-%m")] for d in span(START,CAL_END)])
# id, name, category, pack, cost per case, price per case, popularity
base=[("Classic Cola","Carbonated",1.5),("Lemon Lime Fizz","Carbonated",1.15),("Citrus Charge","Carbonated",1.0),
      ("Orange Burst","Carbonated",.8),("Mango Drink","Juice Drink",.9),("Packaged Water","Water",1.3)]
products=[]
for name,cat,pop in base:
    for pack,mult,pm in [("250 ml",1.0,1.1),("1.25 L",1.35,.85)]:
        cost=round((180 if cat=="Water" else 330 if cat=="Carbonated" else 390)*mult*random.uniform(.95,1.05),2)
        products.append((len(products)+1,f"{name} {pack}",name,cat,pack,cost,round(cost*random.uniform(1.22,1.40),2),pop*pm))
write(CLEAN/"dim_product.csv",["product_id","product_name","brand_line","category","pack_size","unit_cost","unit_price"],[p[:7] for p in products])
plants=[(1,"Pune Plant",.975),(2,"Noida Plant",.955),(3,"Sri City Plant",.935)]
write(CLEAN/"dim_plant.csv",["plant_id","plant_name"],[p[:2] for p in plants])
whs=[(1,"Mumbai DC","West",1,1.20),(2,"Delhi DC","North",2,1.10),(3,"Chennai DC","South",3,1.00),(4,"Kolkata DC","East",3,.75)]
write(CLEAN/"dim_warehouse.csv",["warehouse_id","warehouse_name","region"],[w[:3] for w in whs])
custs=[(i,f"Customer {i:03d}",whs[(i-1)%4][2],random.choice(["Modern Trade","General Trade","Distributor","Food Service"])) for i in range(1,161)]
write(CLEAN/"dim_customer.csv",["customer_id","customer_name","customer_region","channel"],custs)

season={1:.80,2:.88,3:1.08,4:1.30,5:1.42,6:1.22,7:.90,8:.86,9:.92,10:1.10,11:.98,12:.86}
modes={"Road":(.90,1.0),"Rail":(.84,.75),"Express":(.96,1.8)}
sales,prod,inv=[],[],[]; oid=bid=0
for p in products:
    pid,cost,price,pop=p[0],p[5],p[6],p[7]
    for wid,_,region,plant,size in whs:
        eff=plants[plant-1][2]; lines=.55*pop*size; mean_q=random.randint(35,70)
        base_d=lines*mean_q; safety_days=random.choice([2,3,4,6,9,14])
        on_hand=int(base_d*(safety_days+10)); pipeline=[]; hist=[base_d*season[1]]*28
        local=[c[0] for c in custs if c[2]==region]
        for d in span(START,END):
            for b in [b for b in pipeline if b["done"]==d]:
                on_hand+=b["qty"]; pipeline.remove(b)
            growth=1+.09*(d-START).days/365
            lam=lines*season[d.month]*growth
            n=int(lam)+(random.random()<lam-int(lam))
            if random.random()<.15: n+=1 if random.random()<.5 else -min(n,1)
            demand=0
            for _ in range(n):
                oid+=1; q=max(5,int(random.gauss(mean_q,mean_q*.3))); demand+=q
                ship=min(q,on_hand); on_hand-=ship
                mode=random.choices(list(modes),[.7,.18,.12])[0]; p_on,cf=modes[mode]
                if d.month in (7,8) and mode=="Road": p_on-=.08   # monsoon
                sla={"Road":3,"Rail":5,"Express":1}[mode]; promised=d+timedelta(sla)
                delivered=""; reason=""; freight=0.0
                if ship:
                    if random.random()>p_on:
                        delivered=promised+timedelta(random.randint(1,4))
                        reason="Weather" if d.month in (7,8) and random.random()<.6 else random.choice(["Vehicle unavailable","Traffic or transit","Loading delay"])
                    else: delivered=d+timedelta(random.randint(max(1,sla-1),sla))
                    freight=round((150+ship*random.uniform(9,15))*cf,2)
                sales.append([oid,d,pid,wid,random.choice(local),q,ship,price,cost,mode,promised,delivered,reason,freight])
            hist=hist[1:]+[demand]; avg=sum(hist)/28
            if d.weekday()==0:   # weekly production plan
                target=avg*(safety_days+7+5)
                need=int(target-on_hand-sum(b["qty"] for b in pipeline))
                if need>0:
                    bid+=1; factor=random.gauss(eff,.025); reason=""
                    if random.random()<(1-eff)*2:
                        factor-=random.uniform(.08,.25); reason=random.choice(["Machine downtime","Raw material shortage","Labour availability"])
                    actual=int(need*min(max(factor,.6),1.02))
                    if not reason and actual<need*.97: reason="Process loss"
                    due=d+timedelta(5); done=due+timedelta(random.randint(1,3) if random.random()>eff-.08 else 0)
                    pipeline.append({"qty":actual,"done":done})
                    closed=done<=END
                    prod.append([bid,d,pid,wid,plant,need,actual if closed else "",due,done if closed else "",reason if closed else ""])
            inv.append([d,pid,wid,on_hand,int(avg*safety_days),round(avg,2),round(on_hand*cost,2)])

sales.sort(key=lambda r:(r[1],r[0]))
H=["order_line_id","order_date","product_id","warehouse_id","customer_id","qty_ordered","qty_shipped","unit_price","unit_cost","ship_mode","promised_date","delivered_date","delay_reason","freight_cost"]
# Inject realistic data-entry problems into the raw extract
raw=[list(r) for r in sales]
for r in random.sample(raw,int(len(raw)*.04)): r[9]=random.choice([r[9].upper(),r[9].lower(),f"  {r[9]} "])
for r in random.sample(raw,int(len(raw)*.02)):
    if r[12]: r[12]=f" {r[12].upper()} "
dups=[list(r) for r in random.sample(raw,300)]
for r in dups: raw.insert(random.randrange(len(raw)),r)
for _ in range(40): raw.insert(random.randrange(len(raw)),[""]*len(H))
write(RAW/"sales_orders_raw.csv",H,raw)
write(CLEAN/"fact_production.csv",["batch_id","plan_date","product_id","warehouse_id","plant_id","planned_qty","actual_qty","due_date","completion_date","variance_reason"],sorted(prod,key=lambda r:(r[1],r[0])))
write(CLEAN/"fact_inventory_daily.csv",["snapshot_date","product_id","warehouse_id","on_hand_qty","safety_stock_qty","avg_daily_demand_28d","inventory_value"],inv)
