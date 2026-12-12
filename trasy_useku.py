"""Trasy úseků mezi zastávkami po skutečné síti linek (pro mapu ve vizualizaci).

GTFS od KORDIS neobsahuje tvary tras (shapes.txt). Proto se použije vrstva „Trasy linek IDS JMK“
z data.brno.cz (sloučené vedení všech linek, CC BY) a úsek je nejkratší cesta po této síti mezi
zastávkami. Výsledek se ukládá do agregace/useky_trasy.json a počítá se jen pro nové úseky.

Úsek bez rozumné cesty (zastávka daleko od sítě, cesta o hodně delší než vzdušná čára) má hodnotu
null a mapa ho nakreslí rovnou čarou.
"""
import argparse
import json
import math
import time
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree

KOREN = Path(__file__).resolve().parent
AGREGACE = KOREN / "agregace"
CACHE = AGREGACE / "useky_trasy.json"
SIT_URL = ("https://gis.brno.cz/ags1/rest/services/ODAE/ODAE_ids_jmk_sit/FeatureServer/0/query"
           "?where=1%3D1&outFields=objectid_1&outSR=4326&f=geojson")
MAX_PRICHYT_M = 250        # zastávka dál od sítě se nepřichytí
TOLERANCE_M = 6            # zjednodušení čáry (Douglas–Peucker)
LAT0 = 49.2
KX, KY = 111320 * math.cos(math.radians(LAT0)), 110540   # metry na stupeň


def stahni_sit(soubor: Path) -> dict:
    if soubor.exists() and time.time() - soubor.stat().st_mtime < 30 * 86400:
        return json.loads(soubor.read_text(encoding="utf-8"))
    soubor.parent.mkdir(parents=True, exist_ok=True)
    pauza = 30
    for pokus in range(5):
        try:
            with urllib.request.urlopen(SIT_URL, timeout=180) as r:
                data = r.read()
            gj = json.loads(data)
            if gj["features"][0]["geometry"]["coordinates"]:
                soubor.write_bytes(data)
                return gj
        except Exception as e:  # síť nebo zdroj nedostupný
            print(f"Síť linek: pokus {pokus + 1} selhal: {e}")
            time.sleep(pauza)
            pauza *= 2
    if soubor.exists():
        print("Síť linek: používám starší uloženou kopii.")
        return json.loads(soubor.read_text(encoding="utf-8"))
    raise RuntimeError("Síť linek se nepodařilo stáhnout.")


def graf(gj: dict):
    casti = gj["features"][0]["geometry"]["coordinates"]
    uzly, a, b = {}, [], []
    for p in casti:
        prev = None
        for c in p:
            k = (round(c[0], 6), round(c[1], 6))
            i = uzly.setdefault(k, len(uzly))
            if prev is not None and prev != i:
                a.append(prev)
                b.append(i)
            prev = i
    xy = np.array(list(uzly.keys()))          # lon, lat
    m = np.c_[xy[:, 0] * KX, xy[:, 1] * KY]   # metry
    a, b = np.array(a), np.array(b)
    w = np.hypot(*(m[a] - m[b]).T) + 1e-3
    n = len(xy)
    g = csr_matrix((np.r_[w, w], (np.r_[a, b], np.r_[b, a])), shape=(n, n))
    return g, xy, m


def zjednodus(body: np.ndarray, tol: float) -> np.ndarray:
    """Douglas–Peucker nad body v metrech; vrací indexy ponechaných bodů."""
    keep = np.zeros(len(body), bool)
    keep[0] = keep[-1] = True
    zasobnik = [(0, len(body) - 1)]
    while zasobnik:
        i, j = zasobnik.pop()
        if j <= i + 1:
            continue
        p, q = body[i], body[j]
        d = q - p
        delka = np.hypot(*d)
        r = body[i + 1:j] - p
        vzd = np.abs(d[0] * r[:, 1] - d[1] * r[:, 0]) / delka if delka > 0 else np.hypot(r[:, 0], r[:, 1])
        k = int(np.argmax(vzd))
        if vzd[k] > tol:
            keep[i + 1 + k] = True
            zasobnik += [(i, i + 1 + k), (i + 1 + k, j)]
    return np.flatnonzero(keep)


def vsechny_useky() -> set:
    pary = set()
    for f in sorted(AGREGACE.glob("*/useky_*.parquet")):
        u = pd.read_parquet(f, columns=["z_od", "z_do"]).drop_duplicates()
        for x, y in zip(u.z_od, u.z_do):
            if x != y:
                pary.add((min(int(x), int(y)), max(int(x), int(y))))
    return pary


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data", default="data", help="složka pro uloženou síť linek (není v gitu)")
    ap.add_argument("--znovu", action="store_true", help="přepočítat všechny úseky")
    args = ap.parse_args()

    cache = {} if args.znovu or not CACHE.exists() else json.loads(CACHE.read_text(encoding="utf-8"))
    zast = pd.read_csv(AGREGACE / "zastavky.csv", encoding="utf-8-sig").dropna(subset=["lat", "lon"])
    souradnice = {int(r.zastavka_id): (r.lon, r.lat) for r in zast.itertuples()}
    chybi = sorted(p for p in vsechny_useky() - {tuple(map(int, k.split("-"))) for k in cache}
                   if p[0] in souradnice and p[1] in souradnice)
    print(f"Úseky bez trasy: {len(chybi)} (v mezipaměti {len(cache)})")
    if not chybi:
        return

    try:
        g, xy, m = graf(stahni_sit(Path(args.data) / "sit" / "sit.geojson"))
    except RuntimeError as e:  # bez sítě se nové úseky nakreslí rovně, sběr kvůli tomu neselže
        print(f"VAROVÁNÍ: {e} Trasy nových úseků se doplní při dalším běhu.")
        return
    strom = cKDTree(m)
    zast_id = sorted({z for p in chybi for z in p})
    zm = np.array([[souradnice[z][0] * KX, souradnice[z][1] * KY] for z in zast_id])
    vzd, uzel = strom.query(zm)
    prichyt = {z: int(u) for z, u, d in zip(zast_id, uzel, vzd) if d <= MAX_PRICHYT_M}
    zm = dict(zip(zast_id, zm))

    po_zdroji = {}
    for a, b in chybi:
        po_zdroji.setdefault(a, []).append(b)
    zdroje = list(po_zdroji)
    nalezeno = 0
    for start in range(0, len(zdroje), 40):
        davka = [z for z in zdroje[start:start + 40] if z in prichyt]
        if davka:
            limit = max(max(2.5 * np.hypot(*(zm[a] - zm[b])) + 1500 for b in po_zdroji[a]) for a in davka)
            dist, pred = dijkstra(g, indices=[prichyt[a] for a in davka], return_predecessors=True,
                                  limit=limit)
        for a in zdroje[start:start + 40]:
            for b in po_zdroji[a]:
                klic = f"{a}-{b}"
                cache[klic] = None
                if a not in prichyt or b not in prichyt:
                    continue
                r = davka.index(a)
                cil = prichyt[b]
                vzdusna = float(np.hypot(*(zm[a] - zm[b])))
                delka = dist[r, cil]
                if not np.isfinite(delka) or delka > max(2.5 * vzdusna, vzdusna + 1000):
                    continue
                cesta = [cil]
                while cesta[-1] != prichyt[a]:
                    cesta.append(pred[r, cesta[-1]])
                cesta.reverse()
                body = m[cesta]
                ponech = zjednodus(body, TOLERANCE_M)
                cache[klic] = [[round(float(xy[i, 1]), 5), round(float(xy[i, 0]), 5)] for i in np.array(cesta)[ponech]]
                nalezeno += 1
    print(f"Trasa nalezena pro {nalezeno} z {len(chybi)} nových úseků.")
    radky = [f"{json.dumps(k)}:{json.dumps(cache[k], separators=(',', ':'))}" for k in sorted(cache)]
    CACHE.write_text("{\n" + ",\n".join(radky) + "\n}\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
