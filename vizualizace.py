"""Stránka vizualizace.html a její data (_site/data/viz.json) ze souhrnů ve vystup/.

Volá ji web.py. Grafy jsou ručně kreslené SVG, mapa je Leaflet s podkladem OpenStreetMap.
"""
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
VYSTUP = ROOT / "vystup"

TYPY = ["tramvaj", "trolejbus", "autobus MHD", "regionální autobus", "vlak"]
MHD = ["tramvaj", "trolejbus", "autobus MHD"]
VSE = "vše"
MHD_BRNO = "MHD Brno"
OBDOBI = ["celý den", "ranní špička", "odpolední špička", "ostatní"]
MIN_PRUCHODU_ZASTAVKA = 30
MIN_JIZD_USEK = 30


def nacti(jmeno):
    return pd.read_csv(VYSTUP / jmeno, encoding="utf-8-sig", dtype={"linka": str})


def vazeny(df, skupiny, hodnoty=("prumer_min", "podil_nad_3_min"), vaha="pruchodu"):
    d = df.copy()
    for h in hodnoty:
        d[h] = d[h] * d[vaha]
    g = d.groupby(skupiny, observed=True)[[*hodnoty, vaha]].sum()
    for h in hodnoty:
        g[h] = g[h] / g[vaha]
    return g.reset_index()


def s_kombinacemi(df, klic, hodnoty, vaha):
    """Přidá řádky typ_vozidla=vše / MHD Brno a obdobi=celý den (vážené součty)."""
    casti = [df]
    vse = vazeny(df, klic + ["obdobi"], hodnoty, vaha).assign(typ_vozidla=VSE)
    mhd = vazeny(df[df.typ_vozidla.isin(MHD)], klic + ["obdobi"], hodnoty, vaha).assign(typ_vozidla=MHD_BRNO)
    casti += [vse, mhd]
    d = pd.concat(casti, ignore_index=True)
    den = vazeny(d, klic + ["typ_vozidla"], hodnoty, vaha).assign(obdobi="celý den")
    return pd.concat([d, den], ignore_index=True)


def data_mapy():
    z = nacti("zpozdeni_zastavky.csv").dropna(subset=["lat", "lon"])
    z = s_kombinacemi(z, ["zastavka_id"], ("prumer_min", "podil_nad_3_min"), "pruchodu")
    zast = (pd.read_csv(VYSTUP / "zpozdeni_zastavky.csv", encoding="utf-8-sig")
            .dropna(subset=["lat", "lon"]).drop_duplicates("zastavka_id")[["zastavka_id", "nazev", "lat", "lon"]]
            .reset_index(drop=True))
    index = {int(k): i for i, k in enumerate(zast.zastavka_id)}

    u = nacti("zpozdeni_useky.csv")
    u = u[u.z_od.isin(index) & u.z_do.isin(index)].copy()
    u["soucet"] = u.narust_min * u.jizd
    # obousměrně do jedné čáry (na mapě by se směry překrývaly)
    u["a"] = u[["z_od", "z_do"]].min(axis=1)
    u["b"] = u[["z_od", "z_do"]].max(axis=1)
    nedir = u.groupby(["a", "b", "typ_vozidla", "obdobi"])[["soucet", "jizd"]].sum().reset_index()
    nedir["narust_min"] = nedir.soucet / nedir.jizd
    nedir = s_kombinacemi(nedir.rename(columns={"jizd": "pruchodu"}), ["a", "b"], ("narust_min",), "pruchodu")

    vrstvy = {}
    for typ in [VSE, MHD_BRNO, *TYPY]:
        for ob in OBDOBI:
            zs = z[(z.typ_vozidla == typ) & (z.obdobi == ob) & (z.pruchodu >= MIN_PRUCHODU_ZASTAVKA)]
            us = nedir[(nedir.typ_vozidla == typ) & (nedir.obdobi == ob) & (nedir.pruchodu >= MIN_JIZD_USEK)]
            if zs.empty and us.empty:
                continue
            vrstvy[f"{typ}|{ob}"] = {
                "z": [[index[int(r.zastavka_id)], round(r.prumer_min, 2), int(r.pruchodu), round(r.podil_nad_3_min, 3)]
                      for r in zs.itertuples() if int(r.zastavka_id) in index],
                "u": [[index[int(r.a)], index[int(r.b)], round(r.narust_min, 3), int(r.pruchodu)]
                      for r in us.itertuples()],
            }

    # tabulka úseků s největším nárůstem (směrově, MHD Brno, celý den)
    smer = u.groupby(["z_od", "nazev_od", "z_do", "nazev_do", "typ_vozidla"])[["soucet", "jizd"]].sum().reset_index()
    smer["narust_min"] = smer.soucet / smer.jizd
    top = {}
    for typ in [MHD_BRNO, *TYPY]:
        d = smer[smer.typ_vozidla.isin(MHD if typ == MHD_BRNO else [typ])]
        d = d.groupby(["z_od", "nazev_od", "z_do", "nazev_do"])[["soucet", "jizd"]].sum().reset_index()
        d["narust_min"] = d.soucet / d.jizd
        d = d[d.jizd >= 200].sort_values("narust_min", ascending=False).head(15)
        top[typ] = [[r.nazev_od, r.nazev_do, round(r.narust_min, 2), int(r.jizd)] for r in d.itertuples()]
    # trasy úseků po síti linek (trasy_useku.py), delta kódované v 1e-5 stupně
    trasy = {}
    soubor = ROOT / "agregace" / "useky_trasy.json"
    cache = json.loads(soubor.read_text(encoding="utf-8")) if soubor.exists() else {}
    pouzite = {(a, b) for V in vrstvy.values() for a, b, _, _ in V["u"]}
    zpet = {i: k for k, i in index.items()}
    for a, b in pouzite:
        body = cache.get(f"{min(zpet[a], zpet[b])}-{max(zpet[a], zpet[b])}")
        if not body:
            continue
        if zpet[a] > zpet[b]:
            body = body[::-1]
        cela = [(round(la * 1e5), round(lo * 1e5)) for la, lo in body]
        kod = [*cela[0]]
        for (p1, q1), (p2, q2) in zip(cela, cela[1:]):
            kod += [p2 - p1, q2 - q1]
        trasy[f"{a}-{b}"] = kod
    return {"zastavky": [[r.nazev, round(r.lat, 5), round(r.lon, 5)] for r in zast.itertuples()],
            "vrstvy": vrstvy, "top_useky": top, "trasy": trasy}


def data_grafu():
    th = nacti("zpozdeni_typy_hodiny.csv")
    th_mhd = vazeny(th[th.typ_vozidla.isin(MHD)], ["typ_dne", "hodina"]).assign(typ_vozidla=MHD_BRNO)
    th = pd.concat([th, th_mhd], ignore_index=True)
    hodiny = {}
    for (typ, td), d in th.groupby(["typ_vozidla", "typ_dne"]):
        rada = [None] * 24
        for r in d.itertuples():
            if r.pruchodu >= 200:
                rada[int(r.hodina)] = [round(r.prumer_min, 2), int(r.pruchodu), round(r.podil_nad_3_min, 3)]
        hodiny.setdefault(typ, {})[td] = rada

    ld = nacti("zpozdeni_linky_dny.csv")
    dny = vazeny(ld, ["datum", "typ_vozidla"])
    dny_mhd = vazeny(ld[ld.typ_vozidla.isin(MHD)], ["datum"]).assign(typ_vozidla=MHD_BRNO)
    dny = pd.concat([dny, dny_mhd], ignore_index=True)
    datumy = sorted(dny.datum.unique())
    rady_dny = {typ: [None] * len(datumy) for typ in [MHD_BRNO, *TYPY]}
    for r in dny.itertuples():
        if r.typ_vozidla in rady_dny:
            rady_dny[r.typ_vozidla][datumy.index(r.datum)] = round(r.prumer_min, 2)
    typy_dne = dict(ld.drop_duplicates("datum").set_index("datum").typ_dne)

    li = nacti("zpozdeni_linky.csv")
    lh = nacti("zpozdeni_linky_hodiny.csv")
    profil = {}
    for (typ, linka, td), d in lh.groupby(["typ_vozidla", "linka", "typ_dne"]):
        rada = [None] * 24
        for r in d.itertuples():
            if r.pruchodu >= 20:
                rada[int(r.hodina)] = round(r.prumer_min, 2)
        profil.setdefault(f"{typ}|{linka}", {})[td] = rada

    mhd_celkem = vazeny(li[li.typ_vozidla.isin(MHD)].assign(k=1), ["k"]).iloc[0]
    return {
        "hodiny": hodiny,
        "dny": {"datumy": datumy, "typy_dne": [typy_dne.get(d, "") for d in datumy], "rady": rady_dny},
        "linky": [[r.typ_vozidla, r.linka, int(r.pruchodu), round(r.prumer_min, 2), int(r.median_min),
                   int(r.p90_min), round(r.podil_nad_3_min, 3)] for r in li.itertuples()],
        "profil": profil,
        "souhrn": {"mhd_prumer": round(mhd_celkem.prumer_min, 2), "mhd_podil": round(mhd_celkem.podil_nad_3_min, 3),
                   "mhd_pruchodu": int(mhd_celkem.pruchodu), "od": datumy[0], "do": datumy[-1], "dni": len(datumy)},
    }


def sestav(web: Path, css_zaklad: str, repo: str) -> None:
    (web / "data").mkdir(exist_ok=True)
    data = {**data_grafu(), "mapa": data_mapy(), "typy": TYPY, "obdobi": OBDOBI}
    (web / "data" / "viz.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")),
                                           encoding="utf-8")
    html = (STRANKA.replace("/*CSS_ZAKLAD*/", css_zaklad).replace("/*CSS*/", CSS).replace("/*JS*/", JS)
            .replace("{REPO}", repo))
    (web / "vizualizace.html").write_text(html, encoding="utf-8")


CSS = r"""
.viz{--s1:#257de0;--s2:#f47230;--s3:#00b894;--s4:#f2a600;--s5:#ee7fac;--prum:#8a8f98;
--q1:#cce3fd;--q2:#9dc8f7;--q3:#6aabf1;--q4:#338ced;--q5:#2370cd;--q6:#1757ac;--q7:#0e3d7e;
--d1:#1b64be;--d2:#6aabf1;--d3:#d4d4d4;--d4:#f08a8b;--d5:#c22f30;--tooltip:#1d1f23;--tooltip-text:#fff}
@media (prefers-color-scheme:dark){.viz{--s1:#338ced;--s2:#e76624;--s3:#00a888;--s4:#d28e05;--s5:#e24d8b;--prum:#7c818a;
--q1:#0e3d7e;--q2:#0f4a96;--q3:#1b64be;--q4:#257de0;--q5:#519ced;--q6:#84b9f3;--q7:#b6d5f8;
--d1:#519ced;--d2:#1f5fae;--d3:#4a4a4a;--d4:#b04a4b;--d5:#f08a8b;--tooltip:#e8e6e1;--tooltip-text:#15171a}}
.kpi{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px;margin-top:22px}
.kpi div{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:14px 16px}
.kpi b{display:block;font-size:28px;letter-spacing:-.02em;font-variant-numeric:tabular-nums}
.kpi span{color:var(--muted);font-size:13.5px}
.ovladani{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin:0 0 12px}
.ovladani select,.ovladani input{font:inherit;font-size:14px;padding:6px 10px;border:1px solid var(--line);border-radius:8px;background:var(--panel);color:var(--text)}
.prepinac{display:inline-flex;border:1px solid var(--line);border-radius:8px;overflow:hidden;background:var(--panel)}
.prepinac button{font:inherit;font-size:13.5px;border:0;background:none;color:var(--muted);padding:6px 12px;cursor:pointer}
.prepinac button+button{border-left:1px solid var(--line)}
.prepinac button[aria-pressed=true]{background:var(--text);color:var(--panel)}
.graf{position:relative}#g-poradi{max-width:760px}.graf svg{width:100%;height:auto;display:block;overflow:visible}
.g-mriz{stroke:var(--line);stroke-width:1}.g-osa{font-size:11px;fill:var(--muted)}
.g-pop{font-size:11.5px;fill:var(--text);font-weight:600}
.tip{position:absolute;pointer-events:none;background:var(--tooltip);color:var(--tooltip-text);font-size:12.5px;
padding:7px 9px;border-radius:7px;white-space:nowrap;z-index:5;display:none;line-height:1.45;box-shadow:0 4px 14px rgba(0,0,0,.18)}
.tip i{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:5px;vertical-align:0}
#mapa{height:560px;border-radius:10px;border:1px solid var(--line);z-index:0}
.leaflet-container{background:var(--panel);font:inherit}
.leaflet-tile-pane{filter:grayscale(1) contrast(.9) opacity(.75)}
@media (prefers-color-scheme:dark){.leaflet-tile-pane{filter:grayscale(1) invert(1) brightness(.75) contrast(1.1)}}
.leaflet-tooltip{font-size:12.5px}
.legenda-skala{display:flex;align-items:center;gap:8px;color:var(--muted);font-size:12.5px;margin-top:8px;flex-wrap:wrap}
.legenda-skala .pruh{display:flex}.legenda-skala .pruh i{width:34px;height:10px}
.hm{display:grid;grid-template-columns:120px repeat(24,minmax(0,1fr));gap:2px;font-size:11px}
.hm .b{height:30px;border-radius:3px;display:grid;place-items:center;font-variant-numeric:tabular-nums;font-size:10.5px;overflow:hidden}
@container (max-width:760px){.hm .b{font-size:0}}
#heatmapa{container-type:inline-size}
.hm .h{color:var(--muted);text-align:center}.hm .r{color:var(--muted);align-self:center;font-size:12.5px}
.dva{display:grid;grid-template-columns:repeat(auto-fit,minmax(420px,1fr));gap:16px}
.mala{font-size:13px;color:var(--muted);margin-top:8px}
.tabmini td,.tabmini th{padding:6px 10px}
@media (max-width:700px){.hm{grid-template-columns:70px repeat(24,minmax(0,1fr))}.hm .b{font-size:0}.dva{grid-template-columns:1fr}}
"""

STRANKA = r"""<!doctype html>
<html lang="cs"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Kde a kdy MHD nabírá zpoždění – Brno a IDS JMK</title>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" crossorigin="">
<style>/*CSS_ZAKLAD*//*CSS*/</style></head><body class="viz"><main>
<header><h1>Kde a kdy MHD nabírá zpoždění</h1>
<p id="podtitul">Brno a IDS JMK podle denních archivů poloh vozidel KORDIS.</p>
<div class="odkazy" style="display:flex;gap:16px;margin-top:12px;flex-wrap:wrap"><a href="index.html">Datové sady</a>
<a href="kontrola.html">Kontroly</a><a href="{REPO}">Metodika a kód</a></div></header>

<section class="kpi" id="kpi"></section>

<h2>Kdy: zpoždění během dne</h2>
<p class="popis">Průměrné zpoždění při odjezdu ze zastávky podle hodiny. Odpolední špička je u městské dopravy
výrazně horší než ranní.</p>
<div class="panel"><div class="ovladani"><div class="prepinac" id="hod-den"></div></div>
<div class="graf" id="g-hodiny"></div></div>
<h3 style="font-size:15px;margin:22px 0 8px">Hodina × typ dne</h3>
<div class="panel"><div class="ovladani"><select id="hm-typ" aria-label="Typ vozidla"></select></div>
<div id="heatmapa"></div>
<p class="mala">Číslo v buňce = průměrné zpoždění v minutách, tmavší = větší (na úzké obrazovce po najetí myší).
Prázdné = méně než 200 průjezdů.</p></div>

<h2>Kde: úseky, na kterých vozidla nabírají zpoždění</h2>
<p class="popis">Barva úseku mezi dvěma zastávkami ukazuje, o kolik minut se zpoždění vozidla na tomto úseku
průměrně změní: <b>červená</b> = vozidla tu zpoždění nabírají, <b>modrá</b> = dohánějí. Zastávky jsou obarvené
průměrným zpožděním při odjezdu. Úseky vedou po trasách linek (nejkratší cesta po síti IDS JMK mezi zastávkami), obousměrné jsou
sloučené; najeďte myší pro detail. Kolečkem myši mapa přibližuje po kliknutí do ní.</p>
<div class="ovladani">
<div class="prepinac" id="m-vrstva"></div>
<select id="m-typ" aria-label="Typ vozidla"></select>
<select id="m-obdobi" aria-label="Část dne"></select>
</div>
<div id="mapa"></div>
<div class="legenda-skala" id="m-legenda"></div>
<h3 style="font-size:15px;margin:22px 0 8px">Úseky s největším nárůstem zpoždění <span class="tlumene" id="top-typ"></span></h3>
<div class="tab-obal"><table class="tabmini"><thead><tr><th>#</th><th>Z</th><th>Do</th>
<th class="c">Nárůst na jízdu</th><th class="c">Jízd</th></tr></thead><tbody id="top-useky"></tbody></table></div>
<p class="mala">Směrově, celý den, úseky s aspoň 200 jízdami za sledované období. Nárůst se měří mezi odjezdy ze dvou
po sobě projetých zastávek, tedy včetně stání v zastávce a na křižovatkách.</p>

<h2>Linky</h2>
<p class="popis">Nejvíc zpožděné linky a průběh zpoždění vybrané linky během dne proti průměru jejího typu vozidla.
Kliknutím na pruh se linka zobrazí v profilu.</p>
<div class="panel"><div class="ovladani"><select id="r-typ" aria-label="Typ vozidla"></select>
<span class="tlumene">nejvíc zpožděné linky (aspoň 1 000 průjezdů)</span></div>
<div class="graf" id="g-poradi"></div></div>
<h3 style="font-size:15px;margin:22px 0 8px">Profil linky</h3>
<div class="panel"><div class="ovladani"><input id="l-hledat" list="l-seznam" placeholder="Linka, např. 84" size="12" aria-label="Linka">
<datalist id="l-seznam"></datalist><div class="prepinac" id="l-den"></div></div>
<div class="graf" id="g-linka"></div>
<p class="mala" id="l-popis"></p></div>

<h2>Vývoj po dnech</h2>
<div class="panel"><div class="graf" id="g-dny"></div>
<p class="mala">Průměrné zpoždění za den. Víkendy a svátky jsou podbarvené.</p></div>

<footer>Zdroj: KORDIS JMK – archiv poloh vozidel veřejné dopravy, <a href="https://data.brno.cz">data.brno.cz</a> ·
jízdní řády IDS JMK (GTFS) · trasy linek IDS JMK, <a href="https://data.brno.cz">data.brno.cz</a> · mapový podklad © <a href="https://www.openstreetmap.org/copyright">přispěvatelé OpenStreetMap</a></footer>
</main>
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js" crossorigin=""></script>
<script>/*JS*/</script></body></html>"""

JS = r"""
const TYPY=["tramvaj","trolejbus","autobus MHD","regionální autobus","vlak"];
const BARVA={"tramvaj":"--s1","trolejbus":"--s2","autobus MHD":"--s3","regionální autobus":"--s4","vlak":"--s5","MHD Brno":"--s1"};
const css=v=>getComputedStyle(document.body).getPropertyValue(v).trim();
const des=(x,n=1)=>x==null?"–":x.toFixed(n).replace(".",",");
const cz=x=>x.toLocaleString("cs-CZ");
const pct=x=>des(x*100,0)+" %";
const datumCz=d=>`${+d.slice(8)}. ${+d.slice(5,7)}.`;
const NS="http://www.w3.org/2000/svg";
const jas=h=>{const n=parseInt(h.slice(1),16);return(0.299*(n>>16)+0.587*(n>>8&255)+0.114*(n&255))/255};
function el(tag,at={},rodic){const e=document.createElementNS(NS,tag);for(const k in at)e.setAttribute(k,at[k]);if(rodic)rodic.appendChild(e);return e}
function prepinac(id,volby,vychozi,zmena){
  const box=document.getElementById(id);box.innerHTML="";
  volby.forEach(([hod,text])=>{const b=document.createElement("button");b.textContent=text;b.type="button";
    b.setAttribute("aria-pressed",hod===vychozi);b.onclick=()=>{box.querySelectorAll("button").forEach(x=>x.setAttribute("aria-pressed",x===b));zmena(hod)};box.appendChild(b)});
}
function vyber(id,volby,vychozi,zmena){const s=document.getElementById(id);
  s.innerHTML=volby.map(([h,t])=>`<option value="${h}"${h===vychozi?" selected":""}>${t}</option>`).join("");s.onchange=()=>zmena(s.value)}

/* --- čárový graf s křížem a tooltipem; serie: [{nazev,barva,data:[y|null],carkovane}] --- */
function carovy(cil,{x,popisX,serie,jednotka="min",vyska=260,pozadi=[],popisekKonce=true}){
  const box=document.getElementById(cil);box.innerHTML="";
  const W=640,H=vyska,pl=34,pr=popisekKonce?118:12,pt=12,pb=26;
  const vse=serie.flatMap(s=>s.data).filter(v=>v!=null);
  const ymax=Math.max(1,Math.ceil(Math.max(...vse)));
  const px=i=>pl+(W-pl-pr)*(x.length<2?0.5:i/(x.length-1)), py=v=>H-pb-(H-pb-pt)*v/ymax;
  const svg=el("svg",{viewBox:`0 0 ${W} ${H}`,role:"img"},box);
  pozadi.forEach(i=>{const w=(W-pl-pr)/Math.max(1,x.length-1);el("rect",{x:px(i)-w/2,y:pt,width:w,height:H-pb-pt,fill:"var(--line)",opacity:.45},svg)});
  const krok=ymax<=4?1:Math.ceil(ymax/4);
  for(let v=0;v<=ymax;v+=krok){el("line",{x1:pl,x2:W-pr,y1:py(v),y2:py(v),class:"g-mriz"},svg);
    el("text",{x:pl-6,y:py(v)+4,style:"text-anchor:end",class:"g-osa"},svg).textContent=v}
  x.forEach((v,i)=>{const t=popisX(v,i);if(t)el("text",{x:px(i),y:H-8,style:"text-anchor:middle",class:"g-osa"},svg).textContent=t});
  const konce=[];
  serie.forEach(s=>{let d="",kreslim=false;s.data.forEach((v,i)=>{if(v==null){kreslim=false;return}d+=(kreslim?"L":"M")+px(i).toFixed(1)+","+py(v).toFixed(1);kreslim=true});
    el("path",{d,fill:"none",stroke:`var(${s.barva})`,"stroke-width":2,"stroke-linejoin":"round","stroke-linecap":"round","stroke-dasharray":s.carkovane?"5 4":""},svg);
    const posl=s.data.map((v,i)=>[v,i]).filter(([v])=>v!=null).pop();if(posl&&popisekKonce)konce.push({y:py(posl[0]),x:px(posl[1]),s})});
  // popisky na konci čar, rozestoupené aby se nepřekrývaly
  konce.sort((a,b)=>a.y-b.y);for(let i=1;i<konce.length;i++)if(konce[i].y-konce[i-1].y<13)konce[i].y=konce[i-1].y+13;
  konce.forEach(k=>{el("circle",{cx:k.x,cy:py(k.s.data.filter(v=>v!=null).slice(-1)[0]),r:3,fill:`var(${k.s.barva})`},svg);
    el("text",{x:k.x+8,y:k.y+4,class:"g-pop"},svg).textContent=k.s.nazev});
  // hover
  const kriz=el("line",{y1:pt,y2:H-pb,stroke:"var(--muted)","stroke-width":1,opacity:0},svg);
  const body=serie.map(s=>el("circle",{r:4.5,fill:`var(${s.barva})`,stroke:"var(--panel)","stroke-width":2,opacity:0},svg));
  const tip=document.createElement("div");tip.className="tip";box.appendChild(tip);
  const plocha=el("rect",{x:pl,y:pt,width:W-pl-pr,height:H-pb-pt,fill:"transparent"},svg);
  plocha.addEventListener("mousemove",e=>{const r=svg.getBoundingClientRect();const sx=(e.clientX-r.left)*W/r.width;
    const i=Math.max(0,Math.min(x.length-1,Math.round((sx-pl)/(W-pl-pr)*(x.length-1))));
    kriz.setAttribute("x1",px(i));kriz.setAttribute("x2",px(i));kriz.setAttribute("opacity",.5);
    let radky=[];serie.forEach((s,k)=>{const v=s.data[i];if(v==null){body[k].setAttribute("opacity",0);return}
      body[k].setAttribute("cx",px(i));body[k].setAttribute("cy",py(v));body[k].setAttribute("opacity",1);
      radky.push([v,`<i style="background:var(${s.barva})"></i>${s.nazev}: <b>${des(v,2)} ${jednotka}</b>`])});
    radky.sort((a,b)=>b[0]-a[0]);tip.innerHTML=`<b>${popisX(x[i],i,true)}</b><br>`+radky.map(r=>r[1]).join("<br>");
    tip.style.display="block";const bx=px(i)*r.width/W;tip.style.left=(bx>r.width*0.6?bx-tip.offsetWidth-12:bx+12)+"px";tip.style.top="10px"});
  plocha.addEventListener("mouseleave",()=>{tip.style.display="none";kriz.setAttribute("opacity",0);body.forEach(b=>b.setAttribute("opacity",0))});
}

/* --- vodorovné pruhy pořadí --- */
function pruhy(cil,polozky,barva){
  const box=document.getElementById(cil);box.innerHTML="";
  const W=640,rad=24,pl=58,pr=60,H=polozky.length*rad+6;
  const max=Math.max(...polozky.map(p=>p.v),0.1);
  const svg=el("svg",{viewBox:`0 0 ${W} ${H}`,role:"img"},box);
  const tip=document.createElement("div");tip.className="tip";box.appendChild(tip);
  polozky.forEach((p,i)=>{const y=i*rad+3,w=(W-pl-pr)*p.v/max;
    el("text",{x:pl-8,y:y+rad/2+4,style:"text-anchor:end",class:"g-pop"},svg).textContent=p.nazev;
    const r=el("path",{d:`M${pl},${y+4}h${Math.max(w-4,0)}a4,4 0 0 1 4,4v${rad-16}a4,4 0 0 1 -4,4h-${Math.max(w-4,0)}z`,fill:`var(${barva})`},svg);
    el("text",{x:pl+w+8,y:y+rad/2+4,class:"g-osa",style:"text-anchor:start"},svg).textContent=des(p.v,2)+" min";
    const hit=el("rect",{x:0,y,width:W,height:rad,fill:"transparent"},svg);
    hit.addEventListener("mousemove",e=>{const b=svg.getBoundingClientRect();tip.innerHTML=p.tip;tip.style.display="block";
      tip.style.left=Math.min(e.clientX-b.left+12,b.width-tip.offsetWidth-4)+"px";tip.style.top=(y*b.width/W+rad)+"px";r.setAttribute("opacity",.8)});
    hit.addEventListener("mouseleave",()=>{tip.style.display="none";r.setAttribute("opacity",1)});
    hit.addEventListener("click",()=>{const inp=document.getElementById("l-hledat");inp.value=p.nazev;inp.dispatchEvent(new Event("change"))});
    hit.style.cursor="pointer"});
}

fetch("data/viz.json").then(r=>r.json()).then(D=>{
  const S=D.souhrn;
  document.getElementById("podtitul").textContent=`Brno a IDS JMK, ${datumCz(S.od)} – ${datumCz(S.do)}${S.do.slice(0,4)} (${S.dni} dní). Zpoždění při odjezdu ze zastávek podle denních archivů poloh vozidel KORDIS.`;
  // KPI
  const hp=D.hodiny["MHD Brno"]["pracovní den"];let nh=0;hp.forEach((v,i)=>{if(v&&v[0]>(hp[nh]?.[0]||0))nh=i});
  const mhdLinky=D.linky.filter(l=>["tramvaj","trolejbus","autobus MHD"].includes(l[0])&&l[2]>=1000).sort((a,b)=>b[3]-a[3]);
  const nejl=mhdLinky[0];
  document.getElementById("kpi").innerHTML=[
    [des(S.mhd_prumer,1)+" min","průměrné zpoždění brněnské MHD (tramvaje, trolejbusy, autobusy) při odjezdu ze zastávky"],
    [pct(S.mhd_podil),"odjezdů MHD se zpožděním aspoň 3 minuty"],
    [`${nh}–${nh+1} h`,`nejhorší hodina pracovního dne: v průměru ${des(hp[nh][0],1)} min (MHD Brno)`],
    [nejl?nejl[1]:"–",nejl?`nejvíc zpožděná linka MHD (${nejl[0]}): ${des(nejl[3],1)} min průměrně, ${pct(nejl[6])} odjezdů ≥ 3 min`:""]
  ].map(([b,s])=>`<div><b>${b}</b><span>${s}</span></div>`).join("");

  // KDY – čárový graf
  const DNY=[["pracovní den","Pracovní den"],["sobota","Sobota"],["neděle a svátek","Neděle a svátek"]];
  const h24=[...Array(24).keys()];
  const kresliHod=td=>carovy("g-hodiny",{x:h24,popisX:(h,i,dlouhy)=>dlouhy?`${h}:00–${h}:59`:(h%3===0?h:""),
    serie:TYPY.filter(t=>D.hodiny[t]&&D.hodiny[t][td]).map(t=>({nazev:t,barva:BARVA[t],data:D.hodiny[t][td].map(v=>v?v[0]:null)}))});
  prepinac("hod-den",DNY,"pracovní den",kresliHod);kresliHod("pracovní den");
  // KDY – heatmapa
  const krokyQ=["--q1","--q2","--q3","--q4","--q5","--q6","--q7"];
  const hmTypy=["MHD Brno",...TYPY].filter(t=>D.hodiny[t]);
  const kresliHm=typ=>{const H=D.hodiny[typ];const vse=Object.values(H).flat().filter(Boolean).map(v=>v[0]);const mx=Math.max(...vse,1);
    let s=`<div></div>`+h24.map(h=>`<div class="h">${h%2===0?h:""}</div>`).join("");
    DNY.forEach(([td,t])=>{s+=`<div class="r">${t}</div>`;(H[td]||Array(24).fill(null)).forEach((v,h)=>{
      if(!v){s+=`<div class="b" title="${t} ${h}:00 – málo dat"></div>`;return}
      const k=Math.min(6,Math.floor(v[0]/mx*6.999));const tmava=jas(css(krokyQ[k]))<0.45;
      s+=`<div class="b" style="background:var(${krokyQ[k]});color:${tmava?"#fff":"#1d1f23"}" title="${t} ${h}:00–${h}:59: ${des(v[0],2)} min, ${pct(v[2])} ≥ 3 min, ${cz(v[1])} průjezdů">${des(v[0],1)}</div>`})});
    document.getElementById("heatmapa").innerHTML=`<div class="hm">${s}</div>`};
  vyber("hm-typ",hmTypy.map(t=>[t,t]),"MHD Brno",kresliHm);kresliHm("MHD Brno");

  // KDE – mapa
  const M=D.mapa,Z=M.zastavky;
  const mapa=L.map("mapa",{preferCanvas:true,zoomSnap:0.5,scrollWheelZoom:false}).setView([49.195,16.61],12.5);
  mapa.on("click focus",()=>mapa.scrollWheelZoom.enable());mapa.on("mouseout",()=>mapa.scrollWheelZoom.disable());
  L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png",
    {attribution:'© <a href="https://www.openstreetmap.org/copyright">přispěvatelé OpenStreetMap</a>',maxZoom:19}).addTo(mapa);
  const vrstva=L.layerGroup().addTo(mapa);
  const trasa=(a,b)=>{const k=M.trasy[`${a}-${b}`];if(!k)return[[Z[a][1],Z[a][2]],[Z[b][1],Z[b][2]]];
    const out=[];let la=k[0],lo=k[1];out.push([la/1e5,lo/1e5]);for(let i=2;i<k.length;i+=2){la+=k[i];lo+=k[i+1];out.push([la/1e5,lo/1e5])}return out};
  const DIV=["--d1","--d2","--d3","--d4","--d5"],MEZE_U=[-0.25,-0.05,0.05,0.25];
  const barvaU=v=>css(DIV[MEZE_U.filter(m=>v>m).length]);
  const MEZE_Z=[0.5,1,1.5,2,2.5,3];
  const barvaZ=v=>css(krokyQ[MEZE_Z.filter(m=>v>=m).length]);
  let stav={vrstva:"u",typ:"MHD Brno",obdobi:"celý den"};
  const legenda=()=>{const L=document.getElementById("m-legenda");
    if(stav.vrstva==="u")L.innerHTML=`<span>dohánějí</span><span class="pruh">${DIV.map(d=>`<i style="background:var(${d})"></i>`).join("")}</span><span>nabírají</span>
      <span class="tlumene">změna zpoždění na úseku: pod −0,25 · −0,25 až −0,05 · ±0,05 · 0,05 až 0,25 · nad 0,25 min na jízdu; tloušťka = počet jízd</span>`;
    else L.innerHTML=`<span>0 min</span><span class="pruh">${krokyQ.map(d=>`<i style="background:var(${d})"></i>`).join("")}</span><span>3+ min</span>
      <span class="tlumene">průměrné zpoždění při odjezdu (hranice 0,5 · 1 · 1,5 · 2 · 2,5 · 3 min); velikost = počet odjezdů</span>`};
  const kresliMapu=()=>{vrstva.clearLayers();const V=M.vrstvy[`${stav.typ}|${stav.obdobi}`];if(!V){legenda();return}
    if(stav.vrstva==="u"){const maxJ=Math.max(...V.u.map(u=>u[3]));
      V.u.slice().sort((a,b)=>Math.abs(a[2])-Math.abs(b[2])).forEach(([a,b,v,j])=>{
        L.polyline(trasa(a,b),{color:barvaU(v),weight:1.5+4*Math.sqrt(j/maxJ),opacity:.9,lineCap:"round"})
          .bindTooltip(`<b>${Z[a][0]} – ${Z[b][0]}</b><br>${v>=0?"nabírají":"dohánějí"} ${des(Math.abs(v),2)} min na jízdu<br>${cz(j)} jízd (oba směry)`,{sticky:true}).addTo(vrstva)})}
    else{const maxP=Math.max(...V.z.map(z=>z[2]));
      V.z.slice().sort((a,b)=>a[1]-b[1]).forEach(([i,v,p,podil])=>{
        L.circleMarker([Z[i][1],Z[i][2]],{radius:2.5+7*Math.sqrt(p/maxP),color:css("--panel"),weight:1,fillColor:barvaZ(v),fillOpacity:.95})
          .bindTooltip(`<b>${Z[i][0]}</b><br>průměrně ${des(v,2)} min · ${pct(podil)} odjezdů ≥ 3 min<br>${cz(p)} odjezdů`).addTo(vrstva)})}
    legenda()};
  prepinac("m-vrstva",[["u","Úseky: změna zpoždění"],["z","Zastávky: zpoždění"]],"u",v=>{stav.vrstva=v;kresliMapu()});
  vyber("m-typ",[["MHD Brno","MHD Brno (tram, trol, bus)"],["vše","všechna vozidla"],...TYPY.map(t=>[t,t])],"MHD Brno",v=>{stav.typ=v;kresliMapu();kresliTop()});
  vyber("m-obdobi",D.obdobi.map(o=>[o,o==="ranní špička"?"ranní špička (6–9 h)":o==="odpolední špička"?"odpolední špička (14–18 h)":o==="ostatní"?"mimo špičky":o]),"celý den",v=>{stav.obdobi=v;kresliMapu()});
  const kresliTop=()=>{const t=M.top_useky[stav.typ]||M.top_useky["MHD Brno"];document.getElementById("top-typ").textContent=`– ${M.top_useky[stav.typ]?stav.typ:"MHD Brno"}`;
    document.getElementById("top-useky").innerHTML=t.map((r,i)=>`<tr><td class="tlumene">${i+1}</td><td>${r[0]}</td><td>${r[1]}</td><td class="c">+${des(r[2],2)} min</td><td class="c">${cz(r[3])}</td></tr>`).join("")};
  kresliMapu();kresliTop();

  // LINKY – pořadí
  const kresliPoradi=typ=>{const l=D.linky.filter(x=>(typ==="MHD Brno"?["tramvaj","trolejbus","autobus MHD"].includes(x[0]):x[0]===typ)&&x[2]>=1000)
      .sort((a,b)=>b[3]-a[3]).slice(0,15);
    pruhy("g-poradi",l.map(x=>({nazev:x[1],v:x[3],tip:`<b>Linka ${x[1]}</b> (${x[0]})<br>průměr ${des(x[3],2)} min · medián ${x[4]} · 90 % do ${x[5]} min<br>${pct(x[6])} odjezdů ≥ 3 min · ${cz(x[2])} průjezdů<br><span style="opacity:.7">klik = profil linky</span>`})),
      typ==="MHD Brno"?"--s3":BARVA[typ])};
  vyber("r-typ",[["MHD Brno","MHD Brno"],...TYPY.map(t=>[t,t])],"MHD Brno",kresliPoradi);kresliPoradi("MHD Brno");
  // LINKY – profil
  const linkyMap={};D.linky.forEach(l=>{(linkyMap[l[1]]=linkyMap[l[1]]||[]).push(l)});
  document.getElementById("l-seznam").innerHTML=Object.keys(linkyMap).sort((a,b)=>a.localeCompare(b,"cs",{numeric:true})).map(l=>`<option value="${l}">`).join("");
  let lden="pracovní den";
  const kresliLinku=()=>{const n=document.getElementById("l-hledat").value.trim();const zaz=(linkyMap[n]||[]).sort((a,b)=>b[2]-a[2])[0];
    if(!zaz){document.getElementById("g-linka").innerHTML='<p class="tlumene">Linka nenalezena.</p>';document.getElementById("l-popis").textContent="";return}
    const [typ,,pr,prum,med,p90,podil]=zaz;const P=(D.profil[`${typ}|${n}`]||{})[lden]||Array(24).fill(null);
    const prumTyp=(D.hodiny[typ]?.[lden]||Array(24).fill(null)).map(v=>v?v[0]:null);
    carovy("g-linka",{x:h24,popisX:(h,i,dl)=>dl?`${h}:00–${h}:59`:(h%3===0?h:""),serie:[
      {nazev:`linka ${n}`,barva:BARVA[typ],data:P},{nazev:`průměr: ${typ}`,barva:"--prum",data:prumTyp,carkovane:true}]});
    document.getElementById("l-popis").textContent=`Linka ${n} (${typ}): za celé období průměrně ${des(prum,2)} min, medián ${med} min, 9 z 10 odjezdů do ${p90} min, ${pct(podil)} odjezdů ≥ 3 min (${cz(pr)} průjezdů). Hodiny s méně než 20 průjezdy chybí.`};
  const inp=document.getElementById("l-hledat");inp.value=nejl?nejl[1]:"1";inp.addEventListener("change",kresliLinku);inp.addEventListener("input",()=>{if(linkyMap[inp.value.trim()])kresliLinku()});
  prepinac("l-den",DNY.map(([h,t])=>[h,t.split(" ")[0]]),"pracovní den",v=>{lden=v;kresliLinku()});kresliLinku();

  // VÝVOJ
  const Dd=D.dny;const vikend=Dd.typy_dne.map((t,i)=>t!=="pracovní den"?i:-1).filter(i=>i>=0);
  const krok=Math.max(1,Math.ceil(Dd.datumy.length/10));
  carovy("g-dny",{x:Dd.datumy,popisX:(d,i,dl)=>dl?`${datumCz(d)} (${Dd.typy_dne[i]})`:(i%krok===0?datumCz(d):""),pozadi:vikend,vyska:240,
    serie:TYPY.map(t=>({nazev:t,barva:BARVA[t],data:Dd.rady[t]}))});
});
"""
