"""Z denních souborů archivu KORDIS vytvoří průjezdy zastávkami a souhrny zpoždění.

    python zpracuj_data.py                       # data z ./data (nebo $ZPOZDENI_DATA)
    python zpracuj_data.py --data "D:/Data/Zpoždění MHD"

Vstup:  <data>/surova/RRRR/kordis_RRRR-MM-DD.parquet     (stahni_archiv.py)
        <data>/gtfs/gtfs_RRRR-MM-DD.zip                   (stahni_archiv.py --gtfs; názvy linek a zastávek)
Výstup: <data>/pruchody/RRRR/pruchody_RRRR-MM-DD.parquet  jeden řádek = vozidlo projelo zastávkou
        agregace/RRRR/histogram_RRRR-MM-DD.parquet        počty průjezdů po minutách zpoždění (v repozitáři)
        agregace/pokryti_dnu.csv, pokryti_hodiny.csv      kontrolní počty za dny a hodiny (v repozitáři)
        vystup/*.csv a vystup/souhrn.md                   souhrny ze všech dní v agregace/

Zpracují se jen dny, které ještě nemají histogram; souhrny se pokaždé přepočítají ze všech histogramů.
"""

import argparse
import datetime as dt
import io
import os
import re
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

KOREN = Path(__file__).parent
VYSTUP = KOREN / "vystup"
AGREGACE = KOREN / "agregace"
TZ = "Europe/Prague"

TYPY = {0: "tramvaj", 1: "trolejbus", 2: "autobus MHD", 4: "regionální autobus", 5: "vlak"}
ZPOZDENI_MIN, ZPOZDENI_MAX = -30, 120   # mimo tento rozsah (minuty) je hodnota považována za chybnou
NAD = 3                                  # práh „zpožděného“ průjezdu v minutách


# ---------------------------------------------------------------- svátky ČR
def velikonoce(rok: int) -> dt.date:
    a, b, c = rok % 19, rok // 100, rok % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    mesic = (h + l - 7 * m + 114) // 31
    den = (h + l - 7 * m + 114) % 31 + 1
    return dt.date(rok, mesic, den)


def svatky(rok: int) -> set:
    pevne = ["01-01", "05-01", "05-08", "07-05", "07-06", "09-28", "10-28", "11-17", "12-24", "12-25", "12-26"]
    s = {dt.date.fromisoformat(f"{rok}-{d}") for d in pevne}
    ned = velikonoce(rok)
    s |= {ned - dt.timedelta(2), ned + dt.timedelta(1)}   # Velký pátek, Velikonoční pondělí
    return s


def typ_dne(den: dt.date) -> str:
    if den in svatky(den.year) or den.weekday() == 6:
        return "neděle a svátek"
    return "sobota" if den.weekday() == 5 else "pracovní den"


# ---------------------------------------------------------------- číselníky z GTFS
def nacti_gtfs(slozka: Path, den: str):
    """Vrátí (linky, zastávky) z posledního GTFS uloženého nejpozději v daný den (jinak nejstaršího)."""
    soubory = sorted((slozka / "gtfs").glob("gtfs_*.zip"))
    if not soubory:
        return {}, {}, ""
    vhodne = [s for s in soubory if s.stem[5:] <= den] or soubory[:1]
    with zipfile.ZipFile(vhodne[-1]) as z:
        routes = pd.read_csv(io.BytesIO(z.read("routes.txt")), dtype=str, encoding="utf-8-sig")
        stops = pd.read_csv(io.BytesIO(z.read("stops.txt")), dtype=str, encoding="utf-8-sig")
    r = routes.route_id.str.extract(r"^L(\d+)D")[0]
    linky = dict(zip(r.dropna().astype(int), routes.route_short_name[r.notna()]))
    cislo = stops.stop_id.str.extract(r"^U(\d+)Z")[0]
    st = stops[cislo.notna()].assign(c=cislo.dropna().astype(int))
    zastavky = st.drop_duplicates("c").set_index("c").stop_name.to_dict()
    # souřadnice uzlu = průměr jeho nástupišť
    st = st.assign(lat=pd.to_numeric(st.stop_lat), lon=pd.to_numeric(st.stop_lon))
    souradnice = (st.groupby("c").agg(nazev=("stop_name", "first"), lat=("lat", "mean"), lon=("lon", "mean"))
                  .round({"lat": 6, "lon": 6}).rename_axis("zastavka_id").reset_index())
    uloz_souradnice(souradnice)
    return linky, zastavky, vhodne[-1].name


def uloz_souradnice(nove: pd.DataFrame) -> None:
    """agregace/zastavky.csv: všechny uzly, které se kdy v GTFS objevily (novější GTFS přepíše starší údaje)."""
    cesta = AGREGACE / "zastavky.csv"
    if cesta.exists():
        stare = pd.read_csv(cesta, encoding="utf-8-sig")
        nove = pd.concat([stare[~stare.zastavka_id.isin(set(nove.zastavka_id))], nove], ignore_index=True)
    AGREGACE.mkdir(exist_ok=True)
    nove.sort_values("zastavka_id").to_csv(cesta, index=False, encoding="utf-8-sig", lineterminator="\n")


# ---------------------------------------------------------------- průjezdy
def pruchody_dne(soubor: Path, linky: dict, zastavky: dict, gtfs_nazev: str = "") -> tuple:
    df = pd.read_parquet(soubor)
    zaznamu = len(df)
    df = df[df.VType.isin(list(TYPY))].copy()
    df = df.sort_values(["ID", "TimeUpdated"], kind="stable")
    klic = ["ID", "LineID", "Course", "LastStopID"]
    zmena = (df[klic].ne(df[klic].shift())).any(axis=1)
    p = df[zmena]
    out = pd.DataFrame({
        "cas": p.TimeUpdated.dt.tz_convert(TZ).dt.tz_localize(None),
        "vozidlo": p.ID.astype("Int32"),
        "typ_vozidla": p.VType.map(TYPY),
        "linka": p.LineID.map(lambda x: linky.get(int(x), str(x)) if pd.notna(x) else None),
        "linka_id": p.LineID,
        "kurz": p.Course,
        "trasa_id": p.RouteID,
        "zastavka_id": p.LastStopID,
        "zastavka": p.LastStopID.map(lambda x: zastavky.get(int(x)) if pd.notna(x) else None),
        "cil_id": p.FinalStopID,
        "cil": p.FinalStopID.map(lambda x: zastavky.get(int(x)) if pd.notna(x) else None),
        "zpozdeni_min": p.Delay,
        "nizkopodlazni": p.LF,
        "lat": p.LatE6 / 1e6,
        "lng": p.LngE6 / 1e6,
    })
    out["platne"] = out.zpozdeni_min.between(ZPOZDENI_MIN, ZPOZDENI_MAX)
    info = {"zaznamu": zaznamu, "zaznamu_vozidel_linek": len(df), "pruchodu": len(out),
            "vozidel": int(out.vozidlo.nunique()), "linek": int(out.linka.nunique()),
            "neplatnych_zpozdeni": int((~out.platne).sum()),
            "zastavky_bez_nazvu": int(out.zastavka.isna().sum()),
            "linky_mimo_gtfs": int(p.LineID.dropna().astype(int).map(lambda x: x not in linky).sum()),
            "gtfs": gtfs_nazev}
    return out.sort_values(["linka_id", "kurz", "cas"]).reset_index(drop=True), info


# ---------------------------------------------------------------- agregace (histogramy)
def histogram_dne(p: pd.DataFrame, den: str) -> pd.DataFrame:
    """Počty průjezdů po celých minutách zpoždění: z nich jdou přesně spočítat průměr, medián i percentily
    za libovolné období, aniž by bylo potřeba držet všechny průjezdy."""
    p = p[p.platne]
    return (p.assign(hodina=p.cas.dt.hour, zpozdeni_min=p.zpozdeni_min.round().astype(int))
            .groupby(["typ_vozidla", "linka", "hodina", "zpozdeni_min"]).size().rename("pocet")
            .reset_index().assign(datum=den))


def obdobi(hodina: pd.Series) -> pd.Series:
    """Část dne: ranní špička 6–9 h, odpolední špička 14–18 h, ostatní."""
    return pd.Series(["ostatní"] * len(hodina), index=hodina.index).mask(hodina.between(6, 8), "ranní špička") \
        .mask(hodina.between(14, 17), "odpolední špička")


def zastavky_dne(p: pd.DataFrame, den: str) -> pd.DataFrame:
    """Zpoždění při odjezdu ze zastávky: součty za uzel × typ vozidla × část dne."""
    p = p[p.platne & p.zastavka_id.notna() & (p.zastavka_id > 0)]
    p = p.assign(obdobi=obdobi(p.cas.dt.hour), nad=(p.zpozdeni_min >= NAD).astype(int))
    return (p.groupby(["zastavka_id", "typ_vozidla", "obdobi"])
            .agg(pocet=("zpozdeni_min", "size"), soucet_min=("zpozdeni_min", "sum"), pocet_nad=("nad", "sum"))
            .astype("int32").reset_index().assign(datum=den))


def useky_dne(p: pd.DataFrame, den: str) -> pd.DataFrame:
    """Úsek = jízda vozidla mezi dvěma po sobě projetými zastávkami téhož kurzu.
    Nárůst = zpoždění při odjezdu z cílové zastávky úseku minus zpoždění při odjezdu z výchozí."""
    q = p.sort_values(["vozidlo", "cas"]).reset_index(drop=True)
    def sl(s, vypln):
        return s.astype(object).where(s.notna(), vypln).to_numpy()
    v, l, k = sl(q.vozidlo, -1), sl(q.linka_id, -1), sl(q.kurz, "")
    z, pl = sl(q.zastavka_id, -1), sl(q.platne, False).astype(bool)
    sec = q.cas.astype("int64").to_numpy() / 1000
    ok = np.zeros(len(q), dtype=bool)
    ok[1:] = ((v[1:] == v[:-1]) & (l[1:] == l[:-1]) & (k[1:] == k[:-1]) & (z[1:] != z[:-1])
              & (z[1:] != -1) & (z[:-1] != -1) & pl[1:] & pl[:-1]
              & ((sec[1:] - sec[:-1]) >= 10) & ((sec[1:] - sec[:-1]) <= 20 * 60))
    pred = q.shift()
    ok = pd.Series(ok, index=q.index)
    u = pd.DataFrame({
        "z_od": pred.zastavka_id[ok].astype("Int32"), "z_do": q.zastavka_id[ok].astype("Int32"),
        "typ_vozidla": q.typ_vozidla[ok], "obdobi": obdobi(pred.cas[ok].dt.hour),
        "narust": (q.zpozdeni_min - pred.zpozdeni_min)[ok],
        "doba_s": (q.cas - pred.cas)[ok].dt.total_seconds().round()})
    u = u[u.narust.between(-15, 30) & (u.z_od > 0) & (u.z_do > 0)]
    return (u.assign(nabral=(u.narust >= 1).astype(int))
            .groupby(["z_od", "z_do", "typ_vozidla", "obdobi"])
            .agg(pocet=("narust", "size"), soucet_narust=("narust", "sum"), pocet_nabral=("nabral", "sum"),
                 soucet_doba_s=("doba_s", "sum"))
            .astype({"pocet": "int32", "soucet_narust": "int32", "pocet_nabral": "int32", "soucet_doba_s": "int32"})
            .reset_index().assign(datum=den))


def pokryti_hodin(p: pd.DataFrame, den: str) -> pd.DataFrame:
    h = (p.assign(hodina=p.cas.dt.hour).groupby("hodina")
         .agg(pruchodu=("vozidlo", "size"), vozidel=("vozidlo", "nunique"))
         .reindex(range(24), fill_value=0).reset_index())
    return h.assign(datum=den, typ_dne=typ_dne(dt.date.fromisoformat(den)))[
        ["datum", "typ_dne", "hodina", "pruchodu", "vozidel"]]


def agreguj(h: pd.DataFrame, skupiny: list) -> pd.DataFrame:
    """Souhrn z histogramu (sloupce zpozdeni_min, pocet)."""
    h = h.sort_values(skupiny + ["zpozdeni_min"])
    g = h.groupby(skupiny, observed=True, sort=False)
    n = g.pocet.transform("sum")
    kum = g.pocet.cumsum()

    def kvantil(q):
        # nejmenší zpoždění, u kterého kumulativní počet dosáhne podílu q
        return h[kum >= q * n].groupby(skupiny, observed=True).zpozdeni_min.first()

    a = pd.DataFrame({
        "pruchodu": g.pocet.sum(),
        "prumer_min": (h.zpozdeni_min * h.pocet).groupby([h[s] for s in skupiny], observed=True).sum()
                      / g.pocet.sum(),
    })
    a["prumer_min"] = a.prumer_min.round(2)
    a["median_min"] = kvantil(0.5)
    a["p90_min"] = kvantil(0.9)
    a[f"podil_nad_{NAD}_min"] = (h.pocet.where(h.zpozdeni_min >= NAD, 0)
                                 .groupby([h[s] for s in skupiny], observed=True).sum() / a.pruchodu).round(4)
    return a.reset_index()


def uloz_csv(df: pd.DataFrame, cesta: Path) -> None:
    df.to_csv(cesta, index=False, encoding="utf-8-sig", lineterminator="\n")


def pripoj(cesta: Path, nove: pd.DataFrame, klic: list) -> pd.DataFrame:
    """Připojí řádky k CSV v agregace/, stejný klíč nahradí."""
    if cesta.exists():
        stare = pd.read_csv(cesta, encoding="utf-8-sig")
        nove = pd.concat([stare[~stare.datum.isin(set(nove.datum))], nove], ignore_index=True)
    nove = nove.sort_values(klic).reset_index(drop=True)
    uloz_csv(nove, cesta)
    return nove


def zpracuj_dny(slozka: Path, znovu: bool) -> list:
    """Zpracuje surové dny, které ještě nemají histogram v agregace/. Vrátí seznam zpracovaných dní."""
    hotove = []
    for soubor in sorted((slozka / "surova").glob("*/kordis_*.parquet")):
        den = re.search(r"(\d{4}-\d{2}-\d{2})", soubor.name).group(1)
        hist_cesta = AGREGACE / den[:4] / f"histogram_{den}.parquet"
        if hist_cesta.exists() and not znovu:
            continue
        linky, zastavky, gtfs_nazev = nacti_gtfs(slozka, den)
        p, info = pruchody_dne(soubor, linky, zastavky, gtfs_nazev)
        cil = slozka / "pruchody" / den[:4] / f"pruchody_{den}.parquet"
        cil.parent.mkdir(parents=True, exist_ok=True)
        p.to_parquet(cil, index=False, compression="zstd")
        hist_cesta.parent.mkdir(parents=True, exist_ok=True)
        histogram_dne(p, den).to_parquet(hist_cesta, index=False, compression="zstd")
        zastavky_dne(p, den).to_parquet(AGREGACE / den[:4] / f"zastavky_{den}.parquet", index=False,
                                        compression="zstd")
        useky_dne(p, den).to_parquet(AGREGACE / den[:4] / f"useky_{den}.parquet", index=False, compression="zstd")
        pripoj(AGREGACE / "pokryti_dnu.csv",
               pd.DataFrame([{"datum": den, "typ_dne": typ_dne(dt.date.fromisoformat(den)), **info}]), ["datum"])
        pripoj(AGREGACE / "pokryti_hodiny.csv", pokryti_hodin(p, den), ["datum", "hodina"])
        hotove.append(den)
        print(den, info, flush=True)
    return hotove


def souhrny() -> None:
    """Souhrny ve vystup/ ze všech denních histogramů v agregace/."""
    soubory = sorted(AGREGACE.glob("*/histogram_*.parquet"))
    if not soubory:
        raise SystemExit("V agregace/ nejsou žádné dny, spusť nejdřív stahni_archiv.py a zpracuj_data.py.")
    h = pd.concat([pd.read_parquet(s) for s in soubory], ignore_index=True)
    h["typ_dne"] = h.datum.map(lambda d: typ_dne(dt.date.fromisoformat(d)))
    pokryti = pd.read_csv(AGREGACE / "pokryti_dnu.csv", encoding="utf-8-sig")
    VYSTUP.mkdir(exist_ok=True)
    uloz_csv(pokryti, VYSTUP / "pokryti_dnu.csv")
    uloz_csv(pd.read_csv(AGREGACE / "pokryti_hodiny.csv", encoding="utf-8-sig"), VYSTUP / "pokryti_hodiny.csv")
    uloz_csv(agreguj(h, ["datum", "typ_dne", "typ_vozidla", "linka"]), VYSTUP / "zpozdeni_linky_dny.csv")
    uloz_csv(agreguj(h, ["typ_vozidla", "linka", "typ_dne", "hodina"]), VYSTUP / "zpozdeni_linky_hodiny.csv")
    th = agreguj(h, ["typ_vozidla", "typ_dne", "hodina"])
    uloz_csv(th, VYSTUP / "zpozdeni_typy_hodiny.csv")
    linky = agreguj(h, ["typ_vozidla", "linka"])
    uloz_csv(linky, VYSTUP / "zpozdeni_linky.csv")
    napis_souhrn(h, linky, th, pokryti)
    souhrny_mista()


def souhrny_mista() -> None:
    """vystup/zastavky.csv a vystup/useky.csv: zpoždění podle místa za celé období."""
    sour = pd.read_csv(AGREGACE / "zastavky.csv", encoding="utf-8-sig") if (AGREGACE / "zastavky.csv").exists() \
        else pd.DataFrame(columns=["zastavka_id", "nazev", "lat", "lon"])
    z = pd.concat([pd.read_parquet(s) for s in sorted(AGREGACE.glob("*/zastavky_*.parquet"))], ignore_index=True)
    z = z.groupby(["zastavka_id", "typ_vozidla", "obdobi"])[["pocet", "soucet_min", "pocet_nad"]].sum().reset_index()
    z["prumer_min"] = (z.soucet_min / z.pocet).round(2)
    z[f"podil_nad_{NAD}_min"] = (z.pocet_nad / z.pocet).round(4)
    z = z.merge(sour, on="zastavka_id", how="left")
    uloz_csv(z[["zastavka_id", "nazev", "lat", "lon", "typ_vozidla", "obdobi", "pocet", "prumer_min",
                f"podil_nad_{NAD}_min"]].rename(columns={"pocet": "pruchodu"}), VYSTUP / "zpozdeni_zastavky.csv")

    u = pd.concat([pd.read_parquet(s) for s in sorted(AGREGACE.glob("*/useky_*.parquet"))], ignore_index=True)
    u = u.groupby(["z_od", "z_do", "typ_vozidla", "obdobi"])[
        ["pocet", "soucet_narust", "pocet_nabral", "soucet_doba_s"]].sum().reset_index()
    u["narust_min"] = (u.soucet_narust / u.pocet).round(3)
    u["podil_nabral"] = (u.pocet_nabral / u.pocet).round(4)
    u["doba_jizdy_s"] = (u.soucet_doba_s / u.pocet).round(0).astype(int)
    s = sour.set_index("zastavka_id")
    u = u.assign(nazev_od=u.z_od.map(s.nazev), nazev_do=u.z_do.map(s.nazev))
    uloz_csv(u[["z_od", "nazev_od", "z_do", "nazev_do", "typ_vozidla", "obdobi", "pocet", "narust_min",
                "podil_nabral", "doba_jizdy_s"]].rename(columns={"pocet": "jizd"}), VYSTUP / "zpozdeni_useky.csv")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", default=os.environ.get("ZPOZDENI_DATA", KOREN / "data"))
    ap.add_argument("--znovu", action="store_true", help="přepočítat i dny, které už mají agregaci")
    ap.add_argument("--nove-dny", help="soubor, kam zapsat seznam nově zpracovaných dní (pro workflow)")
    ap.add_argument("--souhrny", action="store_true", help="jen přepočítat vystup/ z agregace/ (bez denních dat)")
    a = ap.parse_args()
    if a.souhrny:
        souhrny()
        return
    nove = zpracuj_dny(Path(a.data), a.znovu)
    if a.nove_dny:
        Path(a.nove_dny).write_text("\n".join(nove) + ("\n" if nove else ""), encoding="utf-8")
    print(f"nově zpracované dny: {', '.join(nove) if nove else 'žádné'}")
    souhrny()


def napis_souhrn(h, linky, th, pokryti) -> None:
    mhd = ["tramvaj", "trolejbus", "autobus MHD"]
    nad = f"podil_nad_{NAD}_min"
    r = []
    r.append(f"# Souhrn zpoždění – {pokryti.datum.min()} až {pokryti.datum.max()}\n")
    r.append(f"Vytvořeno skriptem `zpracuj_data.py` ze {len(pokryti)} dní. "
             f"Jednotkou je **průjezd vozidla zastávkou** (zpoždění hlášené při odjezdu z poslední zastávky), "
             f"zpoždění v celých minutách, „zpožděný“ = aspoň {NAD} min.\n")
    r.append("## Podle typu vozidla\n")
    t = agreguj(h, ["typ_vozidla"]).sort_values("prumer_min")
    r.append(md(t, ["typ_vozidla", "pruchodu", "prumer_min", "median_min", "p90_min", nad]))
    r.append("\n## Brněnská MHD – průměrné zpoždění podle hodiny (pracovní dny)\n")
    r.append("Hodiny s méně než 200 průjezdy jsou prázdné.\n")
    pr = th[(th.typ_dne == "pracovní den") & th.typ_vozidla.isin(mhd) & (th.pruchodu >= 200)]
    tab = pr.pivot(index="hodina", columns="typ_vozidla", values="prumer_min").reindex(columns=mhd)
    r.append("| hodina | " + " | ".join(mhd) + " |\n|---:|" + "---:|" * len(mhd))
    for h, row in tab.iterrows():
        r.append(f"| {h} | " + " | ".join("" if pd.isna(v) else f"{v:.2f}" for v in row) + " |")
    m = linky[linky.typ_vozidla.isin(mhd) & (linky.pruchodu >= 500)]
    r.append(f"\n## Brněnská MHD – nejvíc zpožděné linky (aspoň 500 průjezdů)\n")
    r.append(md(m.sort_values("prumer_min", ascending=False).head(15),
                ["typ_vozidla", "linka", "pruchodu", "prumer_min", "p90_min", nad]))
    r.append(f"\n## Brněnská MHD – nejpřesnější linky (aspoň 500 průjezdů)\n")
    r.append(md(m.sort_values("prumer_min").head(10),
                ["typ_vozidla", "linka", "pruchodu", "prumer_min", "p90_min", nad]))
    r.append("\n## Pokrytí dnů\n")
    r.append(md(pokryti, ["datum", "typ_dne", "zaznamu", "pruchodu", "vozidel", "linek", "neplatnych_zpozdeni"]))
    (VYSTUP / "souhrn.md").write_text("\n".join(r) + "\n", encoding="utf-8")


def md(df: pd.DataFrame, sloupce: list) -> str:
    radky = ["| " + " | ".join(sloupce) + " |", "|" + "---|" * len(sloupce)]
    for _, row in df[sloupce].iterrows():
        bunky = []
        for s in sloupce:
            v = row[s]
            if isinstance(v, float):
                v = f"{v:.1%}" if s.startswith("podil") else f"{v:.2f}".rstrip("0").rstrip(".")
            bunky.append(str(v))
        radky.append("| " + " | ".join(bunky) + " |")
    return "\n".join(radky)


if __name__ == "__main__":
    main()
