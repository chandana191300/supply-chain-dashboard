"""Renders the Command Center page background (1280x720) and its layout file. Needs playwright."""
from pathlib import Path
import json
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parent.parent
kpi_x=[172+i*221 for i in range(5)]
panels=[(172,192,652,262),(832,192,436,262),(172,462,320,250),(500,462,436,250),(944,462,324,250)]
titles=[("Seasonal Demand and Stockout Rate","Columns: cases ordered. Line: stockout rate"),("Inventory Health by Warehouse","Cover = stock / safety stock"),
 ("Production Attainment by Plant","Actual / planned"),("Late Delivery Rate %","Monthly"),("Delay Reasons","Late shipments")]
names=["OTIF %","Order Fulfilment %","Avg Delivery Days","Stockout Rate %","Production Attainment %"]
slicers=[(12,190,136,70),(12,268,136,70),(12,346,136,70)]
(R/"scripts/command_center_layout.json").write_text(json.dumps({"kpi_x":kpi_x,"panels":panels,"slicers":slicers}))
box=lambda x,y,w,h,inner="",extra="": f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;{extra}">{inner}</div>'
card="background:#fff;border:1px solid #e2e7f0;border-radius:10px;"
html='<body style="margin:0;width:1280px;height:720px;background:#f5f7fb;position:relative;font-family:Segoe UI,Inter,Arial;color:#17213a">'
html+=box(0,0,160,720,'<div style="padding:16px 12px;color:#fff"><b style="font-size:14px">BEVERAGE SUPPLY</b><div style="font-size:9px;letter-spacing:2px">CONTROL TOWER</div><div style="margin-top:96px;font-size:12px;border-bottom:1px solid #3a4763;padding-bottom:5px">Filters</div></div>',"background:#172238")
html+=box(12,650,136,60,"Synthetic data<br>Fictional products<br>Data to 31 Oct 2026","color:#9aa6bf;font-size:10px;line-height:16px")
html+=box(172,8,1096,58,'<div style="font-size:23px;font-weight:700">Supply Chain Analytics</div><div style="font-size:12px;color:#5d6881">Inventory · Demand · Delivery · Production</div>',card+"text-align:center;padding-top:3px")
for x,n in zip(kpi_x,names):
    html+=box(x,72,212,112,f'<div style="font-size:12px;padding:6px 10px">{n}</div>',card)
for (x,y,w,h),(a,b) in zip(panels,titles):
    html+=box(x,y,w,h,f'<div style="padding:8px 12px"><b style="font-size:13px">{a}</b><div style="font-size:10px;color:#6b758d">{b}</div></div>',card)
with sync_playwright() as p:
    br=p.chromium.launch(); g=br.new_page(viewport={"width":1280,"height":720},device_scale_factor=2)
    g.set_content('<meta charset="utf-8">'+html+'</body>'); (R/"powerbi/backgrounds").mkdir(exist_ok=True); g.screenshot(path=str(R/"powerbi/backgrounds/command_center.png"))
