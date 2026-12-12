"""Z denních souborů archivu KORDIS vytvoří průjezdy zastávkami a souhrny zpoždění.

    python zpracuj_data.py                       # data z ./data (nebo $ZPOZDENI_DATA)
    python zpracuj_data.py --data "D:/Data/Zpoždění MHD"

Vstup:  <data>/surova/RRRR/kordis_RRRR-MM-DD.parquet   (stahni_archiv.py)
        <data>/gtfs/gtfs_RRRR-MM-DD.zip                 (stahni_archiv.py --gtfs; názvy linek a zastávek)
Výstup: <data>/pruchody/RRRR/pruchody_RRRR-MM-DD.parquet  jeden řádek = vozidlo projelo zastávkou
        vystup/*.csv a vystup/souhrn.md                   souhrny v repozitáři
"""

import argparse
import datetime as dt
import io
import os
import re
import zipfile
from pathlib import Path

import pandas as pd

KOREN = Path(__file__).parent
VYSTUP = KOREN / "vystup"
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
        return {}, {}
    vhodne = [s for s in soubory if s.stem[5:] <= den] or soubory[:1]
    with zipfile.ZipFile(vhodne[-1]) as z:
        routes = pd.read_csv(io.BytesIO(z.read("routes.txt")), dtype=str, encoding="utf-8-sig")
        stops = pd.read_csv(io.BytesIO(z.read("stops.txt")), dtype=str, encoding="utf-8-sig")
    r = routes.route_id.str.extract(r"^L(\d+)D")[0]
    linky = dict(zip(r.dropna().astype(int), routes.route_short_name[r.notna()]))
    cislo = stops.stop_id.str.extract(r"^U(\d+)Z")[0]
    st = stops[cislo.notna()].assign(c=cislo.dropna().astype(int))
    zastavky = st.drop_duplicates("c").set_index("c").stop_name.to_dict()
    return linky, zastavky


# ---------------------------------------------------------------- průjezdy
def pruchody_dne(soubor: Path, linky: dict, zastavky: dict) -> tuple:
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
            "neplatnych_zpozdeni": int((~out.platne).sum())}
    return out.sort_values(["linka_id", "kurz", "cas"]).reset_index(drop=True), info


def agreguj(df: pd.DataFrame, skupiny: list) -> pd.DataFrame:
    g = df.groupby(skupiny, observed=True).zpozdeni_min
    a = pd.DataFrame({
        "pruchodu": g.size(),
        "prumer_min": g.mean().round(2),
        "median_min": g.median(),
        "p90_min": g.quantile(0.9),
        f"podil_nad_{NAD}_min": g.apply(lambda s: (s >= NAD).mean()).round(4),
    })
    return a.reset_index()


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", default=os.environ.get("ZPOZDENI_DATA", KOREN / "data"))
    ap.add_argument("--znovu", action="store_true", help="přepočítat i už vytvořené průjezdy")
    a = ap.parse_args()
    slozka = Path(a.data)
    VYSTUP.mkdir(exist_ok=True)

    vse, pokryti = [], []
    for soubor in sorted((slozka / "surova").glob("*/kordis_*.parquet")):
        den = re.search(r"(\d{4}-\d{2}-\d{2})", soubor.name).group(1)
        cil = slozka / "pruchody" / den[:4] / f"pruchody_{den}.parquet"
        linky, zastavky = nacti_gtfs(slozka, den)
        p, info = pruchody_dne(soubor, linky, zastavky)
        if a.znovu or not cil.exists():
            cil.parent.mkdir(parents=True, exist_ok=True)
            p.to_parquet(cil, index=False, compression="zstd")
        p["datum"] = den
        p["typ_dne"] = typ_dne(dt.date.fromisoformat(den))
        vse.append(p)
        pokryti.append({"datum": den, "typ_dne": p.typ_dne.iat[0], **info})
        print(den, info, flush=True)

    if not vse:
        raise SystemExit(f"Ve složce {slozka / 'surova'} nejsou žádná data, spusť nejdřív stahni_archiv.py.")
    df = pd.concat(vse, ignore_index=True)
    df = df[df.platne]
    df["hodina"] = df.cas.dt.hour

    pd.DataFrame(pokryti).to_csv(VYSTUP / "pokryti_dnu.csv", index=False, encoding="utf-8-sig")
    agreguj(df, ["datum", "typ_dne", "typ_vozidla", "linka"]).to_csv(
        VYSTUP / "zpozdeni_linky_dny.csv", index=False, encoding="utf-8-sig")
    agreguj(df, ["typ_vozidla", "linka", "typ_dne", "hodina"]).to_csv(
        VYSTUP / "zpozdeni_linky_hodiny.csv", index=False, encoding="utf-8-sig")
    th = agreguj(df, ["typ_vozidla", "typ_dne", "hodina"])
    th.to_csv(VYSTUP / "zpozdeni_typy_hodiny.csv", index=False, encoding="utf-8-sig")
    linky = agreguj(df, ["typ_vozidla", "linka"])
    linky.to_csv(VYSTUP / "zpozdeni_linky.csv", index=False, encoding="utf-8-sig")

    napis_souhrn(df, linky, th, pd.DataFrame(pokryti))


def napis_souhrn(df, linky, th, pokryti) -> None:
    mhd = ["tramvaj", "trolejbus", "autobus MHD"]
    nad = f"podil_nad_{NAD}_min"
    r = []
    r.append(f"# Souhrn zpoždění – {pokryti.datum.min()} až {pokryti.datum.max()}\n")
    r.append(f"Vygenerováno {dt.datetime.now():%d. %m. %Y %H:%M} skriptem `zpracuj_data.py`. "
             f"Jednotkou je **průjezd vozidla zastávkou** (zpoždění hlášené při odjezdu z poslední zastávky), "
             f"zpoždění v celých minutách, „zpožděný“ = aspoň {NAD} min.\n")
    r.append("## Podle typu vozidla\n")
    t = agreguj(df, ["typ_vozidla"]).sort_values("prumer_min")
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
