"""Builds games.html (self-contained) from details.jsonl. Re-run any time after scraping."""
import json, os
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
seen, rows = set(), []
for line in open(os.path.join(HERE, "data", "details.jsonl"), encoding="utf-8"):
    try:
        d = json.loads(line)
    except Exception:
        continue
    if d["appId"] in seen or d.get("free") or not d.get("price") or d.get("currency") != "USD":
        continue
    seen.add(d["appId"])
    rel = None
    try:
        rel = datetime.strptime(d["released"], "%b %d, %Y").strftime("%Y-%m-%d")
    except Exception:
        pass
    rows.append({
        "id": d["appId"], "t": d["title"], "dev": d.get("developer") or "", "g": (d.get("genreId") or "").replace("GAME_", "").title(),
        "p": d["price"], "i": d.get("minInstalls") or 0, "ri": d.get("realInstalls") or 0, "s": round(d["score"], 2) if d.get("score") else None,
        "r": d.get("ratings") or 0, "rel": rel, "iap": bool(d.get("offersIAP")), "ads": bool(d.get("containsAds")),
    })

html = r"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Google Play premium games (US)</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
:root{--bg:#0f1115;--card:#171a21;--line:#272b36;--tx:#e6e8ee;--mut:#8b91a1;--acc:#5aa9ff;--hi:#2a3b1f}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--tx);font:14px/1.4 system-ui,Segoe UI,sans-serif}
header{padding:14px 20px;border-bottom:1px solid var(--line)}h1{margin:0;font-size:18px}.sub{color:var(--mut);font-size:12px;margin-top:2px}
.bar{display:flex;flex-wrap:wrap;gap:10px 16px;padding:12px 20px;background:var(--card);border-bottom:1px solid var(--line);align-items:end}
.bar label{display:flex;flex-direction:column;font-size:11px;color:var(--mut);gap:3px}
input,select{background:#0f1115;color:var(--tx);border:1px solid var(--line);border-radius:6px;padding:6px 8px;font-size:13px}
input[type=number]{width:80px}input[type=text]{width:200px}
.chk{flex-direction:row!important;align-items:center;gap:6px!important;font-size:13px!important;color:var(--tx)!important}
button{background:#222735;color:var(--tx);border:1px solid var(--line);border-radius:6px;padding:6px 10px;cursor:pointer}button:hover{border-color:var(--acc)}
.stats{display:flex;flex-wrap:wrap;gap:10px;padding:12px 20px}.stat{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:8px 12px;min-width:120px}
.stat b{display:block;font-size:18px}.stat span{font-size:11px;color:var(--mut)}
.wrap{padding:0 20px 30px;overflow:auto}table{border-collapse:collapse;width:100%}
th,td{padding:6px 10px;border-bottom:1px solid var(--line);text-align:right;white-space:nowrap}
th:first-child,td:first-child,th:nth-child(2),td:nth-child(2),th:nth-child(3),td:nth-child(3){text-align:left}
th{position:sticky;top:0;background:var(--card);cursor:pointer;user-select:none;font-size:12px;color:var(--mut)}th:hover{color:var(--tx)}
th.s::after{content:" â–²"}th.s.d::after{content:" â–¼"}tr:hover td{background:#1a1e28}tr.hi td{background:var(--hi)}
a{color:var(--acc);text-decoration:none}a:hover{text-decoration:underline}.dim{color:var(--mut)}
.pg{display:flex;gap:8px;align-items:center;padding:10px 20px;color:var(--mut)}
</style></head><body>
<header><h1>Google Play premium games Â· US store Â· USD</h1><div class="sub">Generated __GEN__ Â· __N__ paid games Â· installs are Google's buckets (floor) Â· "Rev proxy" = ratings Ã— price (relative only)</div></header>
<div class="bar">
<label>Search title / developer<input type="text" id="q" placeholder="e.g. zombie, devolver"></label>
<label>Genre<select id="g"><option value="">All</option></select></label>
<label>Price min<input type="number" id="pmin" step="0.5" min="0"></label>
<label>Price max<input type="number" id="pmax" step="0.5" min="0"></label>
<label>Min ratings<input type="number" id="rmin" min="0" value="0"></label>
<label>Min score<input type="number" id="smin" step="0.1" min="0" max="5"></label>
<label>Released after (year)<input type="number" id="ymin" min="2008" max="2030"></label>
<label class="chk"><input type="checkbox" id="noiap"> No IAP</label>
<label class="chk"><input type="checkbox" id="noads"> No ads</label>
<label class="chk"><input type="checkbox" id="actsim"> Action + Sim only</label>
<button id="reset">Reset</button>
</div>
<div class="stats" id="stats"></div>
<div class="wrap"><table><thead><tr id="head"></tr></thead><tbody id="body"></tbody></table></div>
<div class="pg"><button id="prev">â€¹ Prev</button><span id="pginfo"></span><button id="next">Next â€º</button><span>Rows/page <select id="ps"><option>50</option><option selected>100</option><option>250</option><option>1000</option></select></span></div>
<script>
const DATA=__DATA__;
const COLS=[["t","Title"],["dev","Developer"],["g","Genre"],["p","Price"],["r","Ratings"],["s","Score"],["i","Installs (floor)"],["rp","Rev proxy"],["rel","Released"],["iap","IAP"],["ads","Ads"]];
DATA.forEach(d=>{d.rp=Math.round(d.r*d.p)});
const $=id=>document.getElementById(id);
[...new Set(DATA.map(d=>d.g))].sort().forEach(g=>{const o=document.createElement("option");o.value=o.textContent=g;$("g").appendChild(o)});
let sort="r",desc=true,page=0;
$("head").innerHTML=COLS.map(c=>`<th data-k="${c[0]}">${c[1]}</th>`).join("");
$("head").onclick=e=>{const k=e.target.dataset.k;if(!k)return;if(sort===k)desc=!desc;else{sort=k;desc=!["t","dev","g"].includes(k)}page=0;render()};
const fmt=n=>n==null?"â€“":n.toLocaleString();
const med=a=>{if(!a.length)return null;a=[...a].sort((x,y)=>x-y);const m=a.length>>1;return a.length%2?a[m]:(a[m-1]+a[m])/2};
function filtered(){
 const q=$("q").value.toLowerCase(),g=$("g").value,pmin=parseFloat($("pmin").value),pmax=parseFloat($("pmax").value),
  rmin=parseInt($("rmin").value)||0,smin=parseFloat($("smin").value),ymin=parseInt($("ymin").value);
 return DATA.filter(d=>(!q||d.t.toLowerCase().includes(q)||d.dev.toLowerCase().includes(q))&&(!g||d.g===g)
  &&(isNaN(pmin)||d.p>=pmin)&&(isNaN(pmax)||d.p<=pmax)&&d.r>=rmin&&(isNaN(smin)||(d.s||0)>=smin)
  &&(isNaN(ymin)||(d.rel&&+d.rel.slice(0,4)>=ymin))&&(!$("noiap").checked||!d.iap)&&(!$("noads").checked||!d.ads)
  &&(!$("actsim").checked||d.g==="Action"||d.g==="Simulation"));
}
function render(){
 const rows=filtered();
 rows.sort((a,b)=>{let x=a[sort],y=b[sort];if(x==null)x=desc?-Infinity:Infinity;if(y==null)y=desc?-Infinity:Infinity;
  const c=typeof x==="string"?x.localeCompare(y):x-y;return desc?-c:c});
 const ps=+$("ps").value,pages=Math.max(1,Math.ceil(rows.length/ps));page=Math.min(page,pages-1);
 $("stats").innerHTML=[["Games",rows.length],["Median price","$"+(med(rows.map(d=>d.p))||0).toFixed(2)],["Median ratings",fmt(med(rows.map(d=>d.r)))],
  ["Median score",(med(rows.map(d=>d.s).filter(x=>x))||0).toFixed(2)],["Median rev proxy","$"+fmt(med(rows.map(d=>d.rp)))]].map(s=>`<div class="stat"><b>${s[1]}</b><span>${s[0]}</span></div>`).join("");
 document.querySelectorAll("th").forEach(th=>{th.className=th.dataset.k===sort?"s"+(desc?" d":""):""});
 $("body").innerHTML=rows.slice(page*ps,(page+1)*ps).map(d=>`<tr class="${d.p>=9.5&&d.p<=10?"hi":""}"><td><a target="_blank" rel="noopener" href="https://play.google.com/store/apps/details?id=${d.id}&gl=us">${d.t.replace(/</g,"&lt;")}</a></td>
  <td class="dim">${d.dev.replace(/</g,"&lt;")}</td><td>${d.g}</td><td>$${d.p.toFixed(2)}</td><td>${fmt(d.r)}</td><td>${d.s??"â€“"}</td><td>${fmt(d.i)}+</td><td>$${fmt(d.rp)}</td>
  <td>${d.rel||"â€“"}</td><td>${d.iap?"yes":""}</td><td>${d.ads?"yes":""}</td></tr>`).join("");
 $("pginfo").textContent=`Page ${page+1} of ${pages} Â· ${rows.length} rows (rows highlighted green are priced ~$9.99)`;
 $("prev").disabled=page===0;$("next").disabled=page>=pages-1;
}
document.querySelectorAll(".bar input,.bar select,#ps").forEach(el=>el.oninput=()=>{page=0;render()});
$("prev").onclick=()=>{page--;render()};$("next").onclick=()=>{page++;render()};
$("reset").onclick=()=>{document.querySelectorAll(".bar input[type=text],.bar input[type=number]").forEach(i=>i.value="");$("rmin").value=0;$("g").value="";
 ["noiap","noads","actsim"].forEach(k=>$(k).checked=false);page=0;render()};
render();
</script></body></html>"""
html = (html.replace("__DATA__", json.dumps(rows, separators=(",", ":")))
            .replace("__GEN__", datetime.now().strftime("%Y-%m-%d %H:%M")).replace("__N__", str(len(rows))))
open(os.path.join(HERE, "data", "games.html"), "w", encoding="utf-8").write(html)
print(len(rows), "games ->", "games.html")

