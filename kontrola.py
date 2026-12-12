"""Přehled kontrol datové sady do vystup/kontrola.html (+ kontrola_stav.txt s celkovým stavem).

Čte jen souhrny ve vystup/, takže běží i v GitHub Actions bez denních dat.
    python kontrola.py
"""
import datetime as dt
import html
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
VYSTUP = ROOT / "vystup"

MAX_ODCHYLKA_DNE = 0.15     # průjezdy dne proti mediánu stejného typu dne
MIN_PODIL_HODINY = 0.5      # hodina s méně než polovinou obvyklých průjezdů = podezření na výpadek
HODINY_PROVOZU = range(5, 23)
MAX_NEPLATNYCH = 0.002
MAX_BEZ_NAZVU = 0.01
TYPY_MHD = ["tramvaj", "trolejbus", "autobus MHD", "regionální autobus", "vlak"]

STAVY = {"ok": ("V pořádku", "✓"), "info": ("Pro informaci", "i"),
         "varovani": ("Ověřit ručně", "!"), "chyba": ("Problém", "✕")}

CSS = """
:root{--bg:#f7f6f3;--panel:#fff;--text:#1d1f23;--muted:#6b6f76;--line:#e4e2dc;
--ok:#2f7d4f;--ok-bg:#e6f2ea;--info:#3a6ea5;--info-bg:#e7eef7;--warn:#a86a00;--warn-bg:#fbf0d9;
--err:#b3261e;--err-bg:#fbe5e3;--accent:#2f7d4f;
--t0:#c0392b;--t1:#2e86c1;--t2:#d68910;--t4:#7d8a2e;--t5:#7a4fa3;--hm:58,110,165;}
@media (prefers-color-scheme:dark){:root{--bg:#15171a;--panel:#1d2024;--text:#e8e6e1;
--muted:#9a9ea5;--line:#30343a;--ok:#6cc08f;--ok-bg:#1c3326;--info:#86b2e0;--info-bg:#1d2a3a;--warn:#e0b04f;
--warn-bg:#3a2e14;--err:#f08a80;--err-bg:#3d1f1c;--accent:#6cc08f;
--t0:#f1948a;--t1:#85c1e9;--t2:#f5b041;--t4:#c5d36b;--t5:#bb8fce;--hm:134,178,224;}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);font:15px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}
main{max-width:1180px;margin:0 auto;padding:28px 16px 64px}
header h1{font-size:26px;margin:0 0 4px;letter-spacing:-.01em}
header p{margin:0;color:var(--muted)}
h2{font-size:18px;margin:40px 0 6px}
.popis{color:var(--muted);margin:0 0 14px;max-width:780px}
.karty{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px;margin-top:22px}
.karta{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:14px 16px;border-top:3px solid var(--line)}
.karta.ok{border-top-color:var(--ok)}.karta.info{border-top-color:var(--info)}
.karta.varovani{border-top-color:var(--warn)}.karta.chyba{border-top-color:var(--err)}
.karta h3{font-size:15px;margin:10px 0 4px}.karta p{margin:0;color:var(--muted);font-size:14px}
.odznak{display:inline-flex;align-items:center;gap:6px;font-size:12.5px;font-weight:600;padding:2px 9px 2px 3px;border-radius:999px;white-space:nowrap}
.odznak b{display:inline-grid;place-items:center;width:18px;height:18px;border-radius:50%;color:var(--panel);font-size:11px}
.odznak.ok{background:var(--ok-bg);color:var(--ok)}.odznak.ok b{background:var(--ok)}
.odznak.info{background:var(--info-bg);color:var(--info)}.odznak.info b{background:var(--info)}
.odznak.varovani{background:var(--warn-bg);color:var(--warn)}.odznak.varovani b{background:var(--warn)}
.odznak.chyba{background:var(--err-bg);color:var(--err)}.odznak.chyba b{background:var(--err)}
.panel{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:16px}
.grafy{display:grid;grid-template-columns:repeat(auto-fit,minmax(340px,1fr));gap:16px}
.grafy svg{width:100%;height:auto;display:block}
.g-nadpis{font-size:13px;font-weight:600;fill:var(--text)}
.g-osa{font-size:11px;fill:var(--muted);text-anchor:middle}.g-osa.l{text-anchor:end}
.g-mriz{stroke:var(--line);stroke-width:1}
.s-prac{fill:var(--info)}.s-vik{fill:var(--warn)}
.legenda{color:var(--muted);font-size:13px;margin-top:8px;display:flex;gap:14px;flex-wrap:wrap}
.legenda i{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:5px;vertical-align:-1px}
.tab-obal{overflow-x:auto;background:var(--panel);border:1px solid var(--line);border-radius:10px}
table{border-collapse:collapse;width:100%;font-size:14px}
th,td{padding:7px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}
thead th{font-size:12.5px;color:var(--muted);font-weight:600;background:var(--panel);position:sticky;top:0}
tbody tr:last-child td{border-bottom:0}
.c{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
.zvyrazni{color:var(--warn);font-weight:600}.chyba-text{color:var(--err);font-weight:600}
.tlumene{color:var(--muted);font-size:12.5px}
.hm td{padding:0;border:0;width:3.6%;height:22px}.hm th{font-weight:400;font-size:11px;color:var(--muted);padding:2px 6px;border:0;white-space:nowrap}
.hm td.vypadek{outline:2px solid var(--err);outline-offset:-2px}
code{font-family:ui-monospace,Consolas,monospace;font-size:13px;background:var(--line);padding:1px 5px;border-radius:4px}
a{color:var(--info)}
footer{margin-top:48px;color:var(--muted);font-size:13px}
"""


def cislo(x):
    return "" if pd.isna(x) else f"{int(x):,}".replace(",", " ")


def des(x, n=2):
    return "" if pd.isna(x) else f"{x:.{n}f}".replace(".", ",")


def proc(x, n=1):
    return "" if pd.isna(x) else f"{x:.{n}%}".replace(".", ",")


def esc(x):
    return html.escape("" if pd.isna(x) else str(x))


def odznak(stav):
    text, ikona = STAVY[stav]
    return f'<span class="odznak {stav}"><b>{ikona}</b>{text}</span>'


def karta(nadpis, stav, popis):
    return (f'<div class="karta {stav}"><div>{odznak(stav)}</div>'
            f'<h3>{nadpis}</h3><p>{popis}</p></div>')


def nejhorsi(stavy):
    poradi = ["ok", "info", "varovani", "chyba"]
    return max(stavy, key=poradi.index) if stavy else "ok"


def nacti(jmeno):
    cesta = VYSTUP / jmeno
    return pd.read_csv(cesta, encoding="utf-8-sig") if cesta.exists() else pd.DataFrame()


def vazeny_prumer(df, skupiny):
    d = df.assign(_s=df.prumer_min * df.pruchodu)
    g = d.groupby(skupiny, observed=True)[["_s", "pruchodu"]].sum()
    return (g._s / g.pruchodu).rename("prumer_min").reset_index()


# --- grafy (SVG bez knihoven) ------------------------------------------------

def graf_dny(dny):
    w, h, pl, pb, pt = 560, 220, 44, 26, 28
    n = len(dny)
    sirka = (w - pl - 8) / n
    maxi = dny.pruchodu.max() or 1
    c = [f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="Průjezdy po dnech">',
         f'<text x="0" y="16" class="g-nadpis">Průjezdy zastávkami za den</text>']
    for k in (0.5, 1):
        y = h - pb - (h - pb - pt) * k
        c.append(f'<line x1="{pl}" x2="{w}" y1="{y:.1f}" y2="{y:.1f}" class="g-mriz"/>'
                 f'<text x="{pl - 4}" y="{y + 4:.1f}" class="g-osa l">{cislo(maxi * k / 1000)} tis.</text>')
    for i, x in enumerate(dny.itertuples()):
        v = (h - pb - pt) * x.pruchodu / maxi
        sx = pl + i * sirka + 2
        trida = "s-prac" if x.typ_dne == "pracovní den" else "s-vik"
        c.append(f'<rect x="{sx:.1f}" y="{h - pb - v:.1f}" width="{max(sirka - 4, 1):.1f}" height="{v:.1f}" rx="2" '
                 f'class="{trida}"><title>{x.datum} ({x.typ_dne}): {cislo(x.pruchodu)} průjezdů, '
                 f'{cislo(x.vozidel)} vozidel</title></rect>')
        if n <= 31 or i % 7 == 0:
            c.append(f'<text x="{sx + sirka / 2 - 2:.1f}" y="{h - 9}" class="g-osa">{x.datum[8:]}.{x.datum[5:7]}.</text>')
    c.append("</svg>")
    return "".join(c)


def graf_linie(df, osa_x, x_popisky, nadpis, jednotka="min"):
    """df: sloupce typ_vozidla, x (číslo), y."""
    w, h, pl, pb, pt = 560, 240, 34, 26, 28
    xs = sorted(df.x.unique())
    if not xs:
        return ""
    xmin, xmax = min(osa_x), max(osa_x)
    ymax = max(df.y.max(), 1)
    ymax = (int(ymax) + 1)
    def px(x): return pl + (w - pl - 10) * (x - xmin) / max(xmax - xmin, 1)
    def py(y): return h - pb - (h - pb - pt) * y / ymax
    c = [f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{nadpis}">',
         f'<text x="0" y="16" class="g-nadpis">{nadpis}</text>']
    for k in range(0, ymax + 1, max(1, ymax // 4)):
        c.append(f'<line x1="{pl}" x2="{w}" y1="{py(k):.1f}" y2="{py(k):.1f}" class="g-mriz"/>'
                 f'<text x="{pl - 4}" y="{py(k) + 4:.1f}" class="g-osa l">{k}</text>')
    for x, t in x_popisky:
        c.append(f'<text x="{px(x):.1f}" y="{h - 9}" class="g-osa">{t}</text>')
    barvy = {"tramvaj": "--t0", "trolejbus": "--t1", "autobus MHD": "--t2", "regionální autobus": "--t4", "vlak": "--t5"}
    for typ, d in df.groupby("typ_vozidla"):
        d = d.sort_values("x")
        body = " ".join(f"{px(a):.1f},{py(b):.1f}" for a, b in zip(d.x, d.y))
        c.append(f'<polyline points="{body}" fill="none" stroke="var({barvy.get(typ, "--muted")})" '
                 f'stroke-width="2" stroke-linejoin="round"><title>{typ}</title></polyline>')
        for a, b in zip(d.x, d.y):
            c.append(f'<circle cx="{px(a):.1f}" cy="{py(b):.1f}" r="2.2" fill="var({barvy.get(typ, "--muted")})">'
                     f'<title>{typ}, {x_nazev(a, osa_x)}: {des(b)} {jednotka}</title></circle>')
    c.append("</svg>")
    return "".join(c)


def x_nazev(a, osa_x):
    return f"{int(a)} h" if max(osa_x) <= 23 else str(a)


def legenda_typu(typy):
    barvy = {"tramvaj": "--t0", "trolejbus": "--t1", "autobus MHD": "--t2", "regionální autobus": "--t4", "vlak": "--t5"}
    return '<div class="legenda">' + "".join(
        f'<span><i style="background:var({barvy[t]})"></i>{t}</span>' for t in typy) + "</div>"


def heatmapa(ph, obvykle):
    """Den × hodina, sytost = průjezdy proti obvyklé hodnotě pro typ dne a hodinu."""
    radky = []
    hlava = "<tr><th></th>" + "".join(f"<th>{h}</th>" for h in range(24)) + "</tr>"
    for (den, typ), d in ph.groupby(["datum", "typ_dne"]):
        bunky = []
        for x in d.sort_values("hodina").itertuples():
            ob = obvykle.get((typ, x.hodina), 0)
            pomer = x.pruchodu / ob if ob else (1 if x.pruchodu else 0)
            maxi = obvykle_max.get(typ, 1)
            sytost = min(x.pruchodu / maxi, 1) if maxi else 0
            vyp = x.hodina in HODINY_PROVOZU and ob and pomer < MIN_PODIL_HODINY
            bunky.append(f'<td class="{"vypadek" if vyp else ""}" style="background:rgba(var(--hm),{0.08 + 0.92 * sytost:.2f})" '
                         f'title="{den} {x.hodina}:00 – {cislo(x.pruchodu)} průjezdů, {cislo(x.vozidel)} vozidel'
                         f'{f", {proc(pomer, 0)} obvyklé hodnoty" if ob else ""}"></td>')
        radky.append(f"<tr><th>{den[8:]}.{den[5:7]}. <span class='tlumene'>{typ[:3]}</span></th>{''.join(bunky)}</tr>")
    return f"<div class='tab-obal' style='padding:8px'><table class='hm'><thead>{hlava}</thead><tbody>{''.join(radky)}</tbody></table></div>"


obvykle_max = {}


def main():
    dny = nacti("pokryti_dnu.csv")
    if dny.empty:
        print("Chybí vystup/pokryti_dnu.csv – nejdřív spusť zpracuj_data.py")
        return 1
    ph = nacti("pokryti_hodiny.csv")
    linky_dny = nacti("zpozdeni_linky_dny.csv")
    typy_hod = nacti("zpozdeni_typy_hodiny.csv")
    dny = dny.sort_values("datum").reset_index(drop=True)
    dnes = dt.date.today()
    karty, stavy = [], []

    # 1) souvislá řada dnů
    od, do = dt.date.fromisoformat(dny.datum.min()), dt.date.fromisoformat(dny.datum.max())
    mame = set(dny.datum)
    chybi = [str(od + dt.timedelta(i)) for i in range((do - od).days + 1) if str(od + dt.timedelta(i)) not in mame]
    s = "chyba" if chybi else "ok"
    karty.append(karta("Souvislá řada dnů", s,
                       f"Chybí {len(chybi)} dní: {', '.join(chybi[:10])}{'…' if len(chybi) > 10 else ''}. "
                       "Z archivu KORDIS už nejdou doplnit." if chybi else
                       f"{od:%d. %m. %Y} – {do:%d. %m. %Y}: {len(dny)} dní bez mezery."))
    stavy.append(s)

    # 2) aktuálnost
    stari = (dnes - do).days
    s = "ok" if stari <= 2 else "varovani" if stari <= 5 else "chyba"
    karty.append(karta("Aktuálnost", s,
                       f"Poslední den {do:%d. %m. %Y}, tedy {stari} dní před sestavením webu. "
                       + ("Archiv drží jen 7 dní: zkontroluj, že stahování běží." if s != "ok" else
                          "Archiv KORDIS končí včerejškem nebo předevčírem, souhrny se obnovují ručně.")))
    stavy.append(s)

    # 3) objem dne proti stejnému typu dne
    med = dny.groupby("typ_dne").pruchodu.transform("median")
    pocet = dny.groupby("typ_dne").pruchodu.transform("size")
    dny["odchylka"] = (dny.pruchodu / med - 1).where(pocet >= 2)
    podezrele = dny[dny.odchylka.abs() > MAX_ODCHYLKA_DNE]
    s = "varovani" if len(podezrele) else "ok"
    karty.append(karta("Objem dat ve dnech", s,
                       f"Průjezdy se od obvyklého počtu pro typ dne liší o víc než {MAX_ODCHYLKA_DNE:.0%}: "
                       + ", ".join(f"{x.datum} ({proc(x.odchylka, 0)})" for x in podezrele.itertuples()) + "."
                       if len(podezrele) else
                       f"Každý den je do ±{MAX_ODCHYLKA_DNE:.0%} od mediánu svého typu dne "
                       f"(pracovní den ~{cislo(dny[dny.typ_dne == 'pracovní den'].pruchodu.median())} průjezdů)."))
    stavy.append(s)

    # 4) výpadky po hodinách
    ob = ph.groupby(["typ_dne", "hodina"]).pruchodu.median()
    obvykle = ob.to_dict()
    obvykle_max.update(ph.groupby("typ_dne").pruchodu.max().to_dict())
    ph["obvykle"] = [obvykle.get((t, h_), 0) for t, h_ in zip(ph.typ_dne, ph.hodina)]
    vyp = ph[ph.hodina.isin(HODINY_PROVOZU) & (ph.obvykle > 0) & (ph.pruchodu < MIN_PODIL_HODINY * ph.obvykle)]
    s = "varovani" if len(vyp) else "ok"
    karty.append(karta("Výpadky během dne", s,
                       f"{len(vyp)} hodin s méně než {MIN_PODIL_HODINY:.0%} obvyklých průjezdů: "
                       + ", ".join(f"{x.datum} {x.hodina}h" for x in vyp.head(12).itertuples())
                       + ("…" if len(vyp) > 12 else "") + ". Viz mapa pokrytí níže."
                       if len(vyp) else
                       f"Mezi {HODINY_PROVOZU.start} a {HODINY_PROVOZU.stop} h má každá hodina aspoň "
                       f"{MIN_PODIL_HODINY:.0%} obvyklých průjezdů (medián pro typ dne a hodinu)."))
    stavy.append(s)

    # 5) neplatná zpoždění
    dny["podil_neplatnych"] = dny.neplatnych_zpozdeni / dny.pruchodu
    celkem = dny.neplatnych_zpozdeni.sum() / dny.pruchodu.sum()
    s = "varovani" if (dny.podil_neplatnych > MAX_NEPLATNYCH).any() else "info"
    karty.append(karta("Nesmyslná zpoždění", s,
                       f"{cislo(dny.neplatnych_zpozdeni.sum())} průjezdů ({proc(celkem, 2)}) má zpoždění mimo "
                       "−30 až 120 min, v souhrnech se nepočítají. "
                       + (f"Některé dny nad {proc(MAX_NEPLATNYCH, 1)}." if s == "varovani" else
                          f"Každý den pod {proc(MAX_NEPLATNYCH, 1)}.")))
    stavy.append(s)

    # 6) spárování s GTFS
    bez_z = dny.zastavky_bez_nazvu.sum() / dny.pruchodu.sum()
    bez_l = dny.linky_mimo_gtfs.sum() / dny.pruchodu.sum()
    s = "varovani" if max(bez_z, bez_l) > MAX_BEZ_NAZVU else "info"
    karty.append(karta("Názvy linek a zastávek (GTFS)", s,
                       f"Bez názvu zastávky {proc(bez_z, 2)} průjezdů (uzly mimo jízdní řád, hlavně železnice mimo kraj), "
                       f"linka mimo GTFS {proc(bez_l, 2)} (ponechán číselný kód). "
                       f"Použité jízdní řády: {', '.join(sorted(dny.gtfs.dropna().unique()))}."))
    stavy.append(s)

    celkovy = nejhorsi(stavy)
    (VYSTUP / "kontrola_stav.txt").write_text(celkovy, encoding="utf-8")

    # grafy
    hod = typy_hod[typy_hod.typ_dne == "pracovní den"].rename(columns={"hodina": "x", "prumer_min": "y"})
    hod = hod[hod.pruchodu >= 200]
    g_hod = graf_linie(hod, list(range(24)), [(h_, str(h_)) for h_ in range(0, 24, 3)],
                       "Průměrné zpoždění podle hodiny – pracovní dny (min)")
    vd = vazeny_prumer(linky_dny, ["datum", "typ_vozidla"])
    poradi = {d: i for i, d in enumerate(sorted(vd.datum.unique()))}
    vd = vd.assign(x=vd.datum.map(poradi), y=vd.prumer_min)
    krok = max(1, len(poradi) // 8)
    g_dny_zp = graf_linie(vd, list(poradi.values()),
                          [(i, f"{d[8:]}.{d[5:7]}.") for d, i in poradi.items() if i % krok == 0],
                          "Průměrné zpoždění po dnech (min)")
    typy = [t for t in TYPY_MHD if t in set(vd.typ_vozidla)]

    radky = "".join(
        f"<tr><td>{x.datum}</td><td>{x.typ_dne}</td><td class='c'>{cislo(x.zaznamu)}</td>"
        f"<td class='c'>{cislo(x.pruchodu)}"
        + (f"<span class='{'zvyrazni' if abs(x.odchylka) > MAX_ODCHYLKA_DNE else 'tlumene'}'> {x.odchylka:+.0%}</span>"
           if pd.notna(x.odchylka) else "")
        + f"</td><td class='c'>{cislo(x.vozidel)}</td><td class='c'>{cislo(x.linek)}</td>"
        f"<td class='c'>{cislo(x.neplatnych_zpozdeni)}</td><td class='c'>{cislo(x.zastavky_bez_nazvu)}</td>"
        f"<td>{esc(x.gtfs)}</td></tr>" for x in dny.itertuples())

    stranka = f"""<!doctype html>
<html lang="cs"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Kontrola – Zpoždění MHD</title><style>{CSS}</style></head><body><main>
<header><h1>Kontrola dat – zpoždění MHD</h1>
<p>Úplnost a věrohodnost denních archivů poloh vozidel KORDIS, {od:%d. %m. %Y} – {do:%d. %m. %Y}.
<a href="index.html">← Datové sady</a> · <a href="vizualizace.html">Vizualizace</a></p>
<div style="margin-top:12px">{odznak(celkovy)}</div></header>
<section class="karty">{''.join(karty)}</section>

<h2>Grafy</h2>
<div class="grafy"><div class="panel">{graf_dny(dny)}
<div class="legenda"><span><i class="s-prac" style="background:var(--info)"></i>pracovní den</span>
<span><i style="background:var(--warn)"></i>sobota, neděle a svátek</span></div></div>
<div class="panel">{g_dny_zp}{legenda_typu(typy)}</div>
<div class="panel">{g_hod}{legenda_typu(typy)}</div></div>

<h2>Pokrytí po hodinách</h2>
<p class="popis">Sytost buňky = počet průjezdů v hodině (vztaženo k maximu typu dne). Červený rámeček = méně než
{MIN_PODIL_HODINY:.0%} obvyklého počtu mezi {HODINY_PROVOZU.start} a {HODINY_PROVOZU.stop} h, tedy pravděpodobný výpadek zdroje.
Po najetí myší se ukáže počet průjezdů a vozidel.</p>
{heatmapa(ph, obvykle)}

<h2>Dny</h2>
<div class="tab-obal"><table><thead><tr><th>Den</th><th>Typ dne</th><th class="c">Hlášení poloh</th>
<th class="c">Průjezdy (proti mediánu)</th><th class="c">Vozidla</th><th class="c">Linky</th>
<th class="c">Neplatná zpoždění</th><th class="c">Zastávky bez názvu</th><th>GTFS</th></tr></thead>
<tbody>{radky}</tbody></table></div>

<footer>Sestaveno {dt.datetime.now():%d. %m. %Y %H:%M} · zdroj KORDIS JMK, data.brno.cz</footer>
</main></body></html>"""
    (VYSTUP / "kontrola.html").write_text(stranka, encoding="utf-8")
    print(f"Kontrola: {celkovy}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
