"""Writes the Power BI Project: TMDL model, DAX list, and a five-page report with visuals."""
import json, csv, uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent; PBI=ROOT/"powerbi"; SM=PBI/"SupplyChain.SemanticModel"; RP=PBI/"SupplyChain.Report"
def w(p,t): p.parent.mkdir(parents=True,exist_ok=True); p.write_text(t,encoding="utf-8")
def tag(s): return str(uuid.uuid5(uuid.NAMESPACE_URL,"v2"+s))
S,P,I,F,PL="fact_sales_orders","fact_production","fact_inventory_daily","fact_forecast","fact_production_plan"
TABLES=["dim_date","dim_product","dim_plant","dim_warehouse","dim_customer",S,P,I,F,PL]
TEXT={"quarter","month_name","year_month","product_name","brand_line","category","pack_size","plant_name","warehouse_name","region","customer_name","customer_region","channel","ship_mode","delay_reason","variance_reason"}
DEC={"unit_cost","unit_price","freight_cost","inventory_value","avg_daily_demand_28d"}
def dtype(c):
    if c in TEXT: return "string","type text"
    if c in DEC: return "decimal" if c!="avg_daily_demand_28d" else "double", "type number"
    if c in ("date_key","forecast_month") or c.endswith("_date"): return "dateTime","type date"
    return "int64","Int64.Type"
INT,PCT,MONEY,NUM="#,0","0.0%","₹#,0","#,0.0"
sales_filter=f"NOT ISBLANK({S}[delivered_date])"
late=f"FILTER({S}, {sales_filter} && {S}[delivered_date] > {S}[promised_date])"
done=f"NOT ISBLANK({P}[actual_qty])"
def latest(expr): return f"CALCULATE({expr}, LASTDATE({I}[snapshot_date]))"
M=[
("Sales and Demand","Total Sales",f"SUMX({S}, {S}[qty_shipped] * {S}[unit_price])",MONEY),
("Sales and Demand","Lost Sales",f"SUMX({S}, ({S}[qty_ordered] - {S}[qty_shipped]) * {S}[unit_price])",MONEY),
("Sales and Demand","Units Ordered",f"SUM({S}[qty_ordered])",INT),
("Sales and Demand","Units Shipped",f"SUM({S}[qty_shipped])",INT),
("Sales and Demand","Order Fulfilment Rate %","DIVIDE([Units Shipped], [Units Ordered])",PCT),
("Sales and Demand","Demand PY",f"VAR LastSale = CALCULATE(MAX({S}[order_date]), REMOVEFILTERS()) RETURN CALCULATE([Units Ordered], SAMEPERIODLASTYEAR(FILTER(VALUES(dim_date[date_key]), dim_date[date_key] <= LastSale)))",INT),
("Sales and Demand","Demand YoY %","IF(HASONEVALUE(dim_date[year]), DIVIDE([Units Ordered] - [Demand PY], [Demand PY]))",PCT),
("Delivery","Shipments",f"COUNTROWS(FILTER({S}, {sales_filter}))",INT),
("Delivery","Late Shipments",f"COUNTROWS({late})",INT),
("Delivery","On-Time Delivery %",f"DIVIDE(COUNTROWS(FILTER({S}, {sales_filter} && {S}[delivered_date] <= {S}[promised_date])), [Shipments])",PCT),
("Delivery","OTIF %",f"DIVIDE(COUNTROWS(FILTER({S}, {sales_filter} && {S}[delivered_date] <= {S}[promised_date] && {S}[qty_shipped] = {S}[qty_ordered])), COUNTROWS({S}))",PCT),
("Delivery","Avg Delay Days (Late Only)",f"AVERAGEX({late}, DATEDIFF({S}[promised_date], {S}[delivered_date], DAY))",NUM),
("Delivery","Freight per Case",f"DIVIDE(SUM({S}[freight_cost]), [Units Shipped])","₹#,0.00"),
("Inventory","Inventory Level (Cases)",latest(f"SUM({I}[on_hand_qty])"),INT),
("Inventory","Inventory Value",latest(f"SUM({I}[inventory_value])"),MONEY),
("Inventory","Safety Stock (Cases)",latest(f"SUM({I}[safety_stock_qty])"),INT),
("Inventory","Days of Cover",f"DIVIDE([Inventory Level (Cases)], {latest(f'SUM({I}[avg_daily_demand_28d])')})",NUM),
("Inventory","Stockout Rate %",f"DIVIDE(COUNTROWS(FILTER({I}, {I}[on_hand_qty] = 0)) + 0, COUNTROWS({I}))",PCT),
("Inventory","Stockout Locations",latest(f"COUNTROWS(FILTER({I}, {I}[on_hand_qty] = 0))")+" + 0",INT),
("Inventory","Low Stock Locations",latest(f"COUNTROWS(FILTER({I}, {I}[on_hand_qty] > 0 && {I}[on_hand_qty] <= {I}[safety_stock_qty]))")+" + 0",INT),
("Inventory","Excess Stock Locations",latest(f"COUNTROWS(FILTER({I}, {I}[on_hand_qty] > {I}[safety_stock_qty] && {I}[on_hand_qty] > 20 * {I}[avg_daily_demand_28d]))")+" + 0",INT),
("Production","Planned Production",f"CALCULATE(SUM({P}[planned_qty]), FILTER({P}, {done}))",INT),
("Production","Actual Production",f"SUM({P}[actual_qty])",INT),
("Production","Production Variance","[Actual Production] - [Planned Production]",INT),
("Production","Production Variance %","DIVIDE([Production Variance], [Planned Production])",PCT),
("Production","Production Attainment %","DIVIDE([Actual Production], [Planned Production])",PCT),
("Planning","Forecast Demand",f"SUM({F}[forecast_qty])",INT),
("Planning","Plan Forecast (Nov)",f"SUM({PL}[forecast_qty])",INT),
("Planning","Plan Stock on Hand",f"SUM({PL}[on_hand_qty])",INT),
("Planning","Plan Open Production",f"SUM({PL}[open_production_qty])",INT),
("Planning","Suggested Production (Nov)",f"SUM({PL}[suggested_production_qty])",INT),
]
M+=[
("Delivery","Avg Delivery Days",f"AVERAGEX(FILTER({S}, {sales_filter}), DATEDIFF({S}[order_date], {S}[delivered_date], DAY))","#,0.00"),
("Delivery","Late Delivery Rate %","DIVIDE([Late Shipments], [Shipments])",PCT),
("Inventory","Cover Ratio","DIVIDE([Inventory Level (Cases)], [Safety Stock (Cases)])","0.00"),
("Inventory","Cover Level",'IF(NOT ISBLANK([Cover Ratio]), VAR n = MIN(8, ROUND([Cover Ratio] * 3, 0)) RETURN REPT("■", n) & REPT("□", 8 - n))',"General"),
("Inventory","Stock Status",'IF(NOT ISBLANK([Inventory Level (Cases)]), IF([Stockout Locations] > 0, "🔴 CRIT", IF([Low Stock Locations] > 0, "🟡 LOW", "🟢 OK")))',"General"),
]
# month-on-month and year-on-year text for the headline cards: (measure, short name, +1 if higher is better, scale, unit)
KPIS=[("OTIF %","OTIF",1,100,"pts"),("Order Fulfilment Rate %","Fulfilment",1,100,"pts"),("Avg Delivery Days","Delivery Days",-1,1,"days"),("Stockout Rate %","Stockout",-1,100,"pts"),("Production Attainment %","Attainment",1,100,"pts")]
for name,short,direction,scale,unit in KPIS:
    for suffix,back,label in [("MoM",1,"vs prior month"),("YoY",12,"vs last year")]:
        dax=(f'VAR A = CALCULATE(MAX({S}[order_date])) '
             f'VAR Cur = CALCULATE([{name}], DATESBETWEEN(dim_date[date_key], EOMONTH(A, -1) + 1, EOMONTH(A, 0))) '
             f'VAR Prev = CALCULATE([{name}], DATESBETWEEN(dim_date[date_key], EOMONTH(A, -{back+1}) + 1, EOMONTH(A, -{back}))) '
             f'VAR Diff = ROUND((Cur - Prev) * {scale}, 2) '
             f'RETURN IF(ISBLANK(Cur) || ISBLANK(Prev), "{label}: n/a", "{label}: " & IF(Diff = 0, "no change", IF(Diff > 0, "▲ ", "▼ ") & FORMAT(ABS(Diff), "0.00") & " {unit} " & IF(Diff * {direction} > 0, "🟢", "🔴")))')
        M.append(("Comparisons",f"{short} {suffix}",dax,"General"))
COLS={}
for t in TABLES:
    with open(ROOT/"data/clean"/f"{t}.csv") as f: cols=next(csv.reader(f))
    COLS[t]=cols; out=[f"table {t}",f"\tlineageTag: {tag(t)}"]
    if t=="dim_date": out.append("\tdataCategory: Time")
    out.append("")
    if t==S:
        for folder,n,d,fmt in M: out+=[f"\tmeasure '{n}' = {d}",*([f"\t\tformatString: {fmt}"] if fmt!="General" else []),f"\t\tdisplayFolder: {folder}",f"\t\tlineageTag: {tag('m'+n)}",""]
    for c in cols:
        d,_=dtype(c); out+=[f"\tcolumn {c}",f"\t\tdataType: {d}"]
        if (t,c)==("dim_date","date_key"): out.append("\t\tisKey")
        if d=="dateTime": out.append("\t\tformatString: yyyy-mm-dd")
        if c=="month_name": out.append("\t\tsortByColumn: month_num")
        out+=["\t\tsummarizeBy: none",f"\t\tlineageTag: {tag(t+c)}",f"\t\tsourceColumn: {c}",""]
    types=", ".join(f'{{"{c}", {dtype(c)[1]}}}' for c in cols)
    out+=[f"\tpartition {t} = m","\t\tmode: import","\t\tsource =","\t\t\t\tlet",
     f'\t\t\t\t    Source = Csv.Document(File.Contents(DataFolder & "\\{t}.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),',
     "\t\t\t\t    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),",
     '\t\t\t\t    Blanks = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),',
     f'\t\t\t\t    Typed = Table.TransformColumnTypes(Blanks, {{{types}}}, "en-US")',"\t\t\t\tin","\t\t\t\t    Typed",""]
    w(SM/"definition/tables"/f"{t}.tmdl","\n".join(out))
rels=[]
for fact,date in [(S,"order_date"),(P,"plan_date"),(I,"snapshot_date"),(F,"forecast_month"),(PL,"forecast_month")]:
    rels+=[(fact,date,"dim_date","date_key"),(fact,"product_id","dim_product","product_id"),(fact,"warehouse_id","dim_warehouse","warehouse_id")]
rels+=[(S,"customer_id","dim_customer","customer_id"),(P,"plant_id","dim_plant","plant_id")]
w(SM/"definition/relationships.tmdl","\n".join(f"relationship {tag(a+b+c)}\n\tfromColumn: {a}.{b}\n\ttoColumn: {c}.{d}\n" for a,b,c,d in rels))
w(SM/"definition/database.tmdl","database\n\tcompatibilityLevel: 1567\n")
w(SM/"definition/model.tmdl","model Model\n\tculture: en-US\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n\nannotation __PBI_TimeIntelligenceEnabled = 0\n\n"+"".join(f"ref table {t}\n" for t in TABLES))
w(SM/"definition/expressions.tmdl",'expression DataFolder = "C:\\SupplyChain_v5\\data\\clean" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]\n')
w(SM/"definition.pbism",json.dumps({"version":"4.0","settings":{}},indent=2))
w(PBI/"SupplyChain.pbip",json.dumps({"version":"1.0","artifacts":[{"report":{"path":"SupplyChain.Report"}}],"settings":{"enableAutoRecovery":True}},indent=2))
w(RP/"definition.pbir",json.dumps({"version":"1.0","datasetReference":{"byPath":{"path":"../SupplyChain.SemanticModel"},"byConnection":None}},indent=2))

# ---- report visuals ----
MNAMES={m[1] for m in M}
def visual(page,n,kind,title,pos,roles):
    froms={}; selects=[]; proj={}
    for role,fields in roles.items():
        proj[role]=[]
        for f in fields:
            if f in MNAMES: table,prop,typ=S,f,"Measure"
            else:
                table,prop=f.split("."); typ="Column"; assert prop in COLS[table],f
            alias=froms.setdefault(table,f"t{len(froms)}"); name=f"{table}.{prop}"
            proj[role].append({"queryRef":name})
            if not any(s["Name"]==name for s in selects):
                selects.append({typ:{"Expression":{"SourceRef":{"Source":alias}},"Property":prop},"Name":name})
    x,y,wd,h=pos; position={"x":x,"y":y,"z":n,"width":wd,"height":h,"tabOrder":n}
    cfg={"name":tag(f"v{page}-{n}").replace("-","")[:20],"layouts":[{"id":0,"position":position}],
      "singleVisual":{"visualType":kind,"projections":proj,"prototypeQuery":{"Version":2,"From":[{"Name":a,"Entity":t,"Type":0} for t,a in froms.items()],"Select":selects},
      "drillFilterOtherVisuals":True,"vcObjects":{"title":[{"properties":{"show":{"expr":{"Literal":{"Value":"true"}}},"text":{"expr":{"Literal":{"Value":f"'{title}'"}}}}}]}}}
    return {"x":x,"y":y,"z":n,"width":wd,"height":h,"config":json.dumps(cfg),"filters":"[]"}
def page(i,name,cards,charts):
    items=[("slicer","Year",(10,10,200,70),{"Values":["dim_date.year"]}),("slicer","Region",(220,10,200,70),{"Values":["dim_warehouse.region"]}),
           ("slicer","Product",(430,10,300,70),{"Values":["dim_product.product_name"]})]
    cw=(1260-10*(len(cards)-1))//len(cards)
    items+=[("card",c,(10+k*(cw+10),90,cw,110),{"Values":[c]}) for k,c in enumerate(cards)]
    slots=[(10,210,625,245),(645,210,625,245),(10,465,625,245),(645,465,625,245)]
    items+=[(k,t,slots[n],r) for n,(k,t,r) in enumerate(charts)]
    return {"name":f"ReportSection{i}","displayName":name,"displayOption":1,"width":1280,"height":720,"ordinal":i,"config":"{}","filters":"[]",
            "visualContainers":[visual(i,n,*it) for n,it in enumerate(items)]}
def chart(kind,title,cat,*vals): return (kind,title,{"Category":[cat],"Y":list(vals)})
def table(title,*fields): return ("tableEx",title,{"Values":list(fields)})
PN,WH="dim_product.product_name","dim_warehouse.warehouse_name"; YM="dim_date.year_month"
pages=[
 page(0,"Executive Overview",["Total Sales","Inventory Level (Cases)","Order Fulfilment Rate %","On-Time Delivery %","Stockout Rate %","Production Variance %"],[
   chart("clusteredColumnChart","Total sales by month",YM,"Total Sales"), chart("clusteredBarChart","Sales by region","dim_warehouse.region","Total Sales"),
   chart("lineChart","Service trend",YM,"Order Fulfilment Rate %","On-Time Delivery %"), chart("clusteredBarChart","Lost sales by product",PN,"Lost Sales")]),
 page(1,"Inventory Analysis",["Inventory Level (Cases)","Inventory Value","Stockout Locations","Low Stock Locations","Excess Stock Locations"],[
   chart("clusteredBarChart","Stock vs safety stock by product",PN,"Inventory Level (Cases)","Safety Stock (Cases)"), chart("lineChart","Stockout rate by month",YM,"Stockout Rate %"),
   table("Stock position",PN,WH,"Inventory Level (Cases)","Safety Stock (Cases)","Days of Cover"), chart("clusteredColumnChart","Inventory value by warehouse",WH,"Inventory Value")]),
 page(2,"Demand Analysis",["Units Ordered","Demand YoY %","Total Sales","Forecast Demand"],[
   chart("lineChart","Actual demand and 3-month forecast",YM,"Units Ordered","Forecast Demand"), chart("clusteredBarChart","Demand by product",PN,"Units Ordered"),
   chart("clusteredColumnChart","Demand by region","dim_warehouse.region","Units Ordered"),
   ("pivotTable","Demand: product by region",{"Rows":[PN],"Columns":["dim_warehouse.region"],"Values":["Units Ordered"]})]),
 page(3,"Delivery Analysis",["On-Time Delivery %","OTIF %","Late Shipments","Avg Delay Days (Late Only)","Freight per Case"],[
   chart("clusteredColumnChart","On-time delivery by transport mode",f"{S}.ship_mode","On-Time Delivery %"), chart("clusteredBarChart","Late shipments by delay reason",f"{S}.delay_reason","Late Shipments"),
   chart("lineChart","On-time delivery by month",YM,"On-Time Delivery %"), table("Warehouse and mode",WH,f"{S}.ship_mode","Shipments","On-Time Delivery %","Freight per Case")]),
 page(4,"Production and Planning",["Planned Production","Actual Production","Production Variance %","Suggested Production (Nov)"],[
   chart("clusteredColumnChart","Planned vs actual by month",YM,"Planned Production","Actual Production"), chart("clusteredBarChart","Attainment by plant","dim_plant.plant_name","Production Attainment %"),
   table("Variance by plant and reason","dim_plant.plant_name",f"{P}.variance_reason","Production Variance"),
   table("November production suggestion",PN,"Plan Forecast (Nov)","Plan Stock on Hand","Plan Open Production","Suggested Production (Nov)")]),
]
off={"properties":{"show":{"expr":{"Literal":{"Value":"false"}}}}}
LAY=json.loads((ROOT/"scripts/command_center_layout.json").read_text())
items=[("slicer",n,tuple(LAY["slicers"][k]),{"Values":[fld]}) for k,(n,fld) in enumerate([("Year","dim_date.year"),("Category","dim_product.category"),("Region","dim_warehouse.region")])]
for k,(name,short,*_) in enumerate(KPIS):
    x=LAY["kpi_x"][k]
    items+=[("card",name,(x+4,92,206,44),{"Values":[name]}),("card",short+" MoM",(x+2,138,210,22),{"Values":[short+" MoM"]}),("card",short+" YoY",(x+2,160,210,22),{"Values":[short+" YoY"]})]
charts=[("lineClusteredColumnComboChart","Demand and stockout",{"Category":[YM],"Y":["Units Ordered"],"Y2":["Stockout Rate %"]}),
 table("Warehouse health",WH,"Inventory Level (Cases)","Cover Level","Cover Ratio","Stock Status"),
 chart("clusteredBarChart","Attainment","dim_plant.plant_name","Production Attainment %"),
 chart("lineChart","Late rate",YM,"Late Delivery Rate %"),
 chart("clusteredBarChart","Delay reasons",f"{S}.delay_reason","Late Shipments")]
for (kind,title,roles),(px,py,pw,ph) in zip(charts,LAY["panels"]):
    items.append((kind,title,(px+6,py+42,pw-12,ph-48),roles))
vis=[]
for n,it in enumerate(items):
    v=visual(9,n,*it); c=json.loads(v["config"]); o=c["singleVisual"]["vcObjects"]
    o["title"]=[off]
    if it[0]!="slicer": o["background"]=[off]
    if it[0]=="card":
        size="9D" if it[1].endswith(("MoM","YoY")) else "22D"
        c["singleVisual"]["objects"]={"categoryLabels":[off],"labels":[{"properties":{"fontSize":{"expr":{"Literal":{"Value":size}}}}}]}
    v["config"]=json.dumps(c); vis.append(v)
center={"name":"ReportSectionCenter","displayName":"Command Center","displayOption":1,"width":1280,"height":720,"ordinal":0,"config":"{}","filters":"[]","visualContainers":vis}
pages=[center]+[{**p,"ordinal":p["ordinal"]+1} for p in pages]
def lit(v): return {"expr":{"Literal":{"Value":v}}}
def obj(**props): return [{"properties":{k:lit(v) for k,v in props.items()}}]
def polish(pg):
    for page_ in pg:
        for v in page_["visualContainers"]:
            c=json.loads(v["config"]); sv=c["singleVisual"]; kind=sv["visualType"]
            o=sv.setdefault("objects",{}); box=sv["vcObjects"]; center_=page_["displayName"]=="Command Center"
            if kind=="slicer":
                o["data"]=obj(mode="'Dropdown'"); o["header"]=obj(show="true",textSize="9D")
                box["title"]=obj(show="false"); box["padding"]=obj(top="2D",bottom="2D",left="4D",right="4D")
            if kind=="card":
                small=sv["projections"]["Values"][0]["queryRef"].endswith(("MoM","YoY"))
                o["categoryLabels"]=obj(show="false"); o["wordWrap"]=obj(show="false")
                o["labels"]=obj(fontSize="8D" if small else ("20D" if center_ else "22D"),labelDisplayUnits="0D" if not small else "1D")
                if center_: box["padding"]=obj(top="0D",bottom="0D",left="0D",right="0D")
            if center_:
                box["border"]=obj(show="false"); box["dropShadow"]=obj(show="false")
            if kind=="tableEx":
                o["total"]=obj(totals="false")
                small_="8D" if center_ else "9D"
                o["values"]=obj(fontSize=small_); o["columnHeaders"]=obj(fontSize=small_)
            if center_ and kind=="tableEx":
                short={"dim_warehouse.warehouse_name":"Warehouse","fact_sales_orders.Inventory Level (Cases)":"Stock","fact_sales_orders.Cover Level":"Level","fact_sales_orders.Cover Ratio":"Ratio","fact_sales_orders.Stock Status":"Status"}
                sv["columnProperties"]={k:{"displayName":n} for k,n in short.items()}
            if kind in ("clusteredBarChart","clusteredColumnChart","lineChart"):
                o["labels"]=obj(show="true" if kind=="clusteredBarChart" else "false")
            # default sort order
            q=sv["prototypeQuery"]
            def order(ref,direction):
                s=next(x for x in q["Select"] if x["Name"]==ref)
                key="Measure" if "Measure" in s else "Column"
                q["OrderBy"]=[{"Direction":direction,"Expression":{key:s[key]}}]
            cat=sv["projections"].get("Category",[{}])[0].get("queryRef")
            if cat=="dim_date.year_month":
                order(cat,1); o["categoryAxis"]=obj(axisType="'Categorical'",preferredCategoryWidth="20D",concatenateLabels="false")
            elif kind=="clusteredBarChart":
                ref=sv["projections"]["Y"][0]["queryRef"]
                order(ref,1 if "Attainment" in ref else 2); o["categoryAxis"]=obj(maxMarginFactor="40L")
            if kind=="tableEx":
                refs=[x["Name"] for x in q["Select"]]
                for want,d in [("fact_sales_orders.Cover Ratio",1),("fact_sales_orders.Days of Cover",1),("fact_sales_orders.Suggested Production (Nov)",2)]:
                    if want in refs: order(want,d); break
            v["config"]=json.dumps(c)
    return pg
def report(pg): return json.dumps({"config":json.dumps({"version":"5.43","themeCollection":{},"activeSectionIndex":0}),"layoutOptimization":0,"sections":pg},indent=2)
w(RP/"report.json",report(polish(pages)))
w(PBI/"fallback_blank_report.json",report([{**p,"visualContainers":[]} for p in pages]))
spec="# Page layout\nUse this to build or repair visuals by hand. Every page has Year, Region and Product slicers.\n"
for p in pages:
    spec+=f"\n## {p['displayName']}\n"
    for v in p["visualContainers"][3:]:
        c=json.loads(v["config"])["singleVisual"]; spec+=f"- **{c['visualType']}**: "+"; ".join(f"{r} = {', '.join(q['queryRef'].split('.',1)[1] for q in qs)}" for r,qs in c["projections"].items())+"\n"
w(ROOT/"docs/PAGE_LAYOUT.md",spec)
w(PBI/"theme.json",json.dumps({"name":"Supply Chain","dataColors":["#0B4F8A","#E07B39","#2E8B57","#8E6BBF","#C94C4C","#4BA3C3"],"background":"#FFFFFF","foreground":"#1F2937","tableAccent":"#0B4F8A"},indent=2))
w(PBI/"dax_measures.dax","\n\n".join(f"-- [{f}]  format: {fmt}\n{n} = {d}" for f,n,d,fmt in M)+"\n")
w(PBI/"relationships.md","| Many side | One side |\n|---|---|\n"+"".join(f"| {a}[{b}] | {c}[{d}] |\n" for a,b,c,d in rels)+"\nAll many-to-one, single direction.\n")
print(len(M),"measures,",len(rels),"relationships,",sum(len(p["visualContainers"]) for p in pages),"visuals")
