"""Sestaví web pro GitHub Pages do složky _site/.

Úvodní stránka se sadami ke stažení (CSV + Excel) a tabulkou linek, přehled kontrol a samotná CSV.
Spouští ho workflow .github/workflows/pages.yml, lokálně:
    python web.py
"""
import json
import shutil
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd

import kontrola
import vizualizace
from kontrola import cislo, esc

ROOT = Path(__file__).resolve().parent
VYSTUP = ROOT / "vystup"
WEB = ROOT / "_site"
REPO = "https://github.com/gjumle/zpozdeni_mhd"
ZDROJ = "https://www.arcgis.com/home/item.html?id=c022f917ab5148658bdce5892d8912ce"

SADY = [
    ("zpozdeni_linky.csv", "Zpoždění linek",
     "Linky za celé sledované období. Jeden řádek = typ vozidla × linka."),
    ("zpozdeni_linky_dny.csv", "Zpoždění linek po dnech",
     "Jeden řádek = den × typ vozidla × linka."),
    ("zpozdeni_linky_hodiny.csv", "Zpoždění linek podle hodiny",
     "Jeden řádek = typ vozidla × linka × typ dne × hodina (0–23)."),
    ("zpozdeni_typy_hodiny.csv", "Zpoždění typů vozidel podle hodiny",
     "Tramvaje, trolejbusy, autobusy, vlaky. Jeden řádek = typ vozidla × typ dne × hodina."),
    ("zpozdeni_zastavky.csv", "Zpoždění na zastávkách",
     "Zpoždění při odjezdu ze zastávky se souřadnicemi. Jeden řádek = zastávka × typ vozidla × část dne."),
    ("zpozdeni_useky.csv", "Změna zpoždění na úsecích",
     "Úsek = jízda mezi dvěma po sobě projetými zastávkami. Jeden řádek = úsek (směrově) × typ vozidla × část dne."),
    ("pokryti_dnu.csv", "Pokrytí dnů",
     "Kontrolní: hlášení poloh, průjezdy, vozidla, linky a chyby za každý den."),
    ("pokryti_hodiny.csv", "Pokrytí hodin",
     "Kontrolní: průjezdy a vozidla za každou hodinu každého dne."),
]

SLOUPCE = [
    ("datum, typ_dne, hodina", "den RRRR-MM-DD; pracovní den / sobota / neděle a svátek; hodina 0–23 (český čas)"),
    ("typ_vozidla", "tramvaj, trolejbus, autobus MHD (vozidla DPMB), regionální autobus, vlak – typ vozidla, ne linky"),
    ("linka", "označení linky z jízdního řádu IDS JMK (1, 30, E50, N89, S2…)"),
    ("pruchodu", "počet průjezdů vozidel zastávkami s platným zpožděním"),
    ("prumer_min, median_min, p90_min", "průměr, medián a 90. percentil zpoždění v minutách"),
    ("podil_nad_3_min", "podíl průjezdů se zpožděním aspoň 3 minuty (0–1)"),
    ("obdobi", "část dne: ranní špička (6–9 h), odpolední špička (14–18 h), ostatní"),
    ("zastavka_id, nazev, lat, lon", "zastávky: číslo uzlu KORDIS, název a souřadnice (průměr nástupišť z GTFS)"),
    ("z_od, z_do, jizd, narust_min, podil_nabral, doba_jizdy_s", "úseky: výchozí a cílová zastávka, počet jízd, průměrná změna "
     "zpoždění na jízdu (kladná = vozidla nabírají), podíl jízd s nárůstem aspoň o 1 min, průměrná doba mezi odjezdy"),
]


def velikost(cesta):
    mb = cesta.stat().st_size / 1_000_000
    return f"{mb:.1f} MB".replace(".", ",") if mb >= 0.1 else f"{max(1, round(cesta.stat().st_size / 1000))} kB"


def main():
    if not (VYSTUP / "pokryti_dnu.csv").exists():
        print("Chybí výstupy ve vystup/ – nejdřív spusť zpracuj_data.py")
        return 1
    if kontrola.main():
        return 1
    shutil.rmtree(WEB, ignore_errors=True)
    WEB.mkdir()
    shutil.copy(VYSTUP / "kontrola.html", WEB / "kontrola.html")
    shutil.copy(VYSTUP / "souhrn.md", WEB / "souhrn.md")

    dny = pd.read_csv(VYSTUP / "pokryti_dnu.csv", encoding="utf-8-sig")
    obdobi = f"{dny.datum.min()} až {dny.datum.max()}"

    karty = []
    for soubor, nazev, popis in SADY:
        cesta = VYSTUP / soubor
        shutil.copy(cesta, WEB / soubor)
        d = pd.read_csv(cesta, encoding="utf-8-sig", dtype={"linka": str})
        xlsx = WEB / cesta.with_suffix(".xlsx").name
        d.to_excel(xlsx, index=False, freeze_panes=(1, 0))
        karty.append(
            f'<div class="karta ok"><h3>{nazev}</h3><p>{popis}</p>'
            f'<p class="meta">{obdobi} · {cislo(len(d))} řádků</p>'
            f'<div class="tlacitka"><a class="tlacitko" href="{soubor}" download>CSV · {velikost(cesta)}</a>'
            f'<a class="tlacitko druhe" href="{xlsx.name}" download>Excel · {velikost(xlsx)}</a></div></div>')

    linky = pd.read_csv(VYSTUP / "zpozdeni_linky.csv", encoding="utf-8-sig", dtype={"linka": str})
    data_linek = json.dumps([
        [r.typ_vozidla, r.linka, int(r.pruchodu), round(r.prumer_min, 2), r.median_min, r.p90_min,
         round(r.podil_nad_3_min, 4)] for r in linky.itertuples()], ensure_ascii=False)
    sloupce = "".join(f"<tr><td><code>{s}</code></td><td>{p}</td></tr>" for s, p in SLOUPCE)
    stav = (VYSTUP / "kontrola_stav.txt").read_text(encoding="utf-8").strip()
    typy = sorted(linky.typ_vozidla.unique(), key=lambda t: kontrola.TYPY_MHD.index(t) if t in kontrola.TYPY_MHD else 99)
    volby = "".join(f'<option>{esc(t)}</option>' for t in typy)

    stranka = f"""<!doctype html>
<html lang="cs"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Zpoždění MHD v Brně a IDS JMK</title><style>{kontrola.CSS}
.meta{{font-size:13px;margin-top:8px!important}}
.tlacitko{{display:inline-block;margin-top:12px;padding:7px 14px;border-radius:8px;background:var(--accent);
color:var(--panel);text-decoration:none;font-weight:600;font-size:14px}}
.tlacitko:hover{{filter:brightness(1.1)}}
.tlacitka{{display:flex;gap:8px;flex-wrap:wrap}}
.tlacitko.druhe{{background:transparent;color:var(--accent);box-shadow:inset 0 0 0 1.5px var(--accent)}}
.odkazy{{display:flex;gap:16px;flex-wrap:wrap;margin-top:14px;align-items:center}}
.filtr{{display:flex;gap:10px;flex-wrap:wrap;margin:0 0 10px}}
.filtr input,.filtr select{{font:inherit;padding:6px 10px;border:1px solid var(--line);border-radius:8px;
background:var(--panel);color:var(--text)}}
th[data-k]{{cursor:pointer;user-select:none}}th[data-k]:hover{{color:var(--text)}}
.pruh{{display:inline-block;height:8px;border-radius:4px;background:var(--warn);vertical-align:middle;margin-left:6px}}
#linky{{max-height:560px;overflow:auto}}
</style></head><body><main>
<header><h1>Zpoždění MHD v Brně a IDS JMK</h1>
<p>Zpoždění tramvají, trolejbusů, autobusů a vlaků IDS JMK podle linek, dnů a hodin. Počítá se
z denních archivů poloh vozidel KORDIS JMK (každé vozidlo hlásí polohu a zpoždění asi po 30 s).
Sledované období {obdobi}.</p>
<div class="odkazy"><a class="tlacitko" style="margin-top:0" href="vizualizace.html">Vizualizace: kde a kdy MHD nabírá zpoždění →</a>
{kontrola.odznak(stav)}<a href="kontrola.html">Přehled kontrol</a>
<a href="{REPO}">Zdrojový kód a dokumentace</a></div></header>

<h2>Datové sady</h2>
<section class="karty">{''.join(karty)}</section>
<p class="popis" style="margin-top:12px">Podrobná data (každé hlášení polohy a každý průjezd zastávkou,
asi 15 MB za den) nejsou na webu kvůli velikosti. Vznikají skripty v <a href="{REPO}">repozitáři</a>.</p>

<h2>Linky</h2>
<p class="popis">Za celé období. Řazení kliknutím na záhlaví. Linky s málo průjezdy (noční, posilové)
mají nespolehlivý průměr.</p>
<div class="filtr"><input id="hledat" placeholder="Hledat linku…" size="16">
<select id="typ"><option value="">všechny typy vozidel</option>{volby}</select>
<label class="tlumene"><input type="checkbox" id="malo" checked> jen linky s aspoň 500 průjezdy</label></div>
<div class="tab-obal" id="linky"><table><thead><tr><th data-k="0">Typ vozidla</th><th data-k="1">Linka</th>
<th data-k="2" class="c">Průjezdy</th><th data-k="3" class="c">Průměr (min)</th><th data-k="4" class="c">Medián</th>
<th data-k="5" class="c">90. percentil</th><th data-k="6" class="c">Zpožděno ≥ 3 min</th></tr></thead>
<tbody id="tb"></tbody></table></div>

<h2>Sloupce souhrnů</h2>
<div class="tab-obal"><table><thead><tr><th>Sloupec</th><th>Význam</th></tr></thead>
<tbody>{sloupce}</tbody></table></div>

<h2>Na co si dát pozor</h2>
<div class="panel"><ul>
<li>Jednotkou je <b>průjezd vozidla zastávkou</b>: zpoždění, které vozidlo hlásí při odjezdu z poslední projeté zastávky.
Linky s mnoha zastávkami mají víc průjezdů. Stání na konečné se počítá jen jednou.</li>
<li>Zpoždění je v celých minutách a téměř nikdy není záporné: předjetí jízdního řádu dispečink nehlásí.</li>
<li>Typ vozidla není typ linky: na některých regionálních linkách jezdí autobusy DPMB, při výluce má linka víc typů.</li>
<li>Hodnoty mimo −30 až 120 min jsou považované za chybné a nepočítají se (viz <a href="kontrola.html">kontroly</a>).</li>
<li>Archiv KORDIS drží jen 7 dní, data se proto ukládají průběžně. Den, který se nestihl uložit, chybí natrvalo.</li>
</ul></div>

<footer>Zdroj: <a href="{ZDROJ}">KORDIS JMK – archiv poloh vozidel veřejné dopravy</a>,
<a href="https://data.brno.cz">data.brno.cz</a> · aktualizováno {datetime.now():%d. %m. %Y}</footer>
</main>
<script>
const D={data_linek};
let k=3,sm=-1;
const f=(x,n=2)=>x.toFixed(n).replace('.',','), cz=x=>x.toLocaleString('cs-CZ');
const mx=Math.max(...D.map(r=>r[3]));
function kresli(){{
  const q=document.getElementById('hledat').value.trim().toLowerCase(), t=document.getElementById('typ').value,
        m=document.getElementById('malo').checked;
  const r=D.filter(x=>(!q||x[1].toLowerCase().startsWith(q))&&(!t||x[0]===t)&&(!m||x[2]>=500))
   .sort((a,b)=>(typeof a[k]==='string'?a[k].localeCompare(b[k],'cs',{{numeric:true}}):a[k]-b[k])*sm);
  document.getElementById('tb').innerHTML=r.map(x=>`<tr><td>${{x[0]}}</td><td><b>${{x[1]}}</b></td>
   <td class="c">${{cz(x[2])}}</td><td class="c">${{f(x[3])}}<span class="pruh" style="width:${{Math.max(0,x[3])/mx*60}}px"></span></td>
   <td class="c">${{x[4]}}</td><td class="c">${{x[5]}}</td><td class="c">${{f(x[6]*100,1)}} %</td></tr>`).join('')
   ||'<tr><td colspan="7" class="tlumene">Nic nenalezeno.</td></tr>';
}}
document.querySelectorAll('th[data-k]').forEach(th=>th.onclick=()=>{{const n=+th.dataset.k;sm=(k===n)?-sm:(n<2?1:-1);k=n;kresli();}});
['hledat','typ','malo'].forEach(i=>document.getElementById(i).addEventListener('input',kresli));
kresli();
</script></body></html>"""
    (WEB / "index.html").write_text(stranka, encoding="utf-8")
    vizualizace.sestav(WEB, kontrola.CSS, REPO)
    print(f"Web: {WEB}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
