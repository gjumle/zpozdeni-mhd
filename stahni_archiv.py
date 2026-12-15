"""Stáhne archiv poloh vozidel KORDIS (posledních 7 dní) a uloží dny, které ještě nemáme.

Jen standardní knihovna Pythonu 3.8+, takže běží i na Synology NAS bez instalace balíčků.

    python stahni_archiv.py                      # data do ./data (nebo $ZPOZDENI_DATA)
    python stahni_archiv.py --data /volume1/data/zpozdeni-mhd
    python stahni_archiv.py --gtfs               # navíc uloží jízdní řád GTFS, když se změnil

Archiv na data.brno.cz obsahuje vždy jen 7 posledních dokončených dní a aktualizuje se denně
kolem 5:30. Skript stačí pouštět jednou denně; když týden nepoběží, dny chybí natrvalo.
Spouštět ho může víc počítačů nad stejnou složkou: soubory se zapisují přes dočasný název
a už uložený den se nepřepisuje.
"""

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import sys
import tempfile
import time
import urllib.request
import zipfile
from pathlib import Path

ARCHIV_ITEM = "c022f917ab5148658bdce5892d8912ce"
ARCHIV_URL = f"https://www.arcgis.com/sharing/rest/content/items/{ARCHIV_ITEM}/data"
GTFS_URL = "https://kordis-jmk.cz/gtfs/gtfs.zip"
USER_AGENT = "zpozdeni-mhd/1.0 (open data collector)"
POKUSY = 6            # počet pokusů o stažení
PRODLEVA = 60         # první prodleva mezi pokusy v sekundách, pak se zdvojnásobuje (max 15 min)
NAZEV_DNE = re.compile(r"^kordis_(\d{4}-\d{2}-\d{2})\.parquet$")


def log(slozka: Path, zprava: str) -> None:
    radek = f"{dt.datetime.now().isoformat(timespec='seconds')} {zprava}"
    print(radek, flush=True)
    try:
        (slozka / "log").mkdir(parents=True, exist_ok=True)
        with open(slozka / "log" / "stahovani.log", "a", encoding="utf-8") as f:
            f.write(radek + "\n")
    except OSError:
        pass  # log nesmí shodit stahování (např. plný disk se ozve jinde)


def popis_odpovedi(soubor: Path, typ: str, ocekavano: str) -> str:
    """Co zdroj vrátil místo ZIPu: typ, velikost a začátek obsahu (pro log a issue)."""
    with open(soubor, "rb") as f:
        zacatek = f.read(200)
    text = " ".join(zacatek.decode("utf-8", "replace").split()).replace("`", "'")
    return (f"typ {typ or 'neuveden'}, staženo {soubor.stat().st_size} B"
            f" (ohlášeno {ocekavano or 'neuvedeno'}), začátek: {text!r}")


def stahni(url: str, cil: Path, slozka: Path) -> None:
    """Stáhne url do souboru cil, opakuje při výpadku sítě nebo zdroje."""
    prodleva = PRODLEVA
    for pokus in range(1, POKUSY + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=120) as r, open(cil, "wb") as f:
                while True:
                    blok = r.read(1 << 20)
                    if not blok:
                        break
                    f.write(blok)
            if not zipfile.is_zipfile(cil):
                raise ValueError("stažený soubor není ZIP: " + popis_odpovedi(
                    cil, r.headers.get("Content-Type"), r.headers.get("Content-Length")))
            return
        except Exception as e:  # noqa: BLE001 – chceme přežít cokoli ze sítě
            log(slozka, f"pokus {pokus}/{POKUSY} o {url} selhal: {e}")
            if pokus == POKUSY:
                raise
            time.sleep(prodleva)
            prodleva = min(prodleva * 2, 900)


def uloz_atomicky(data: bytes, cil: Path) -> None:
    cil.parent.mkdir(parents=True, exist_ok=True)
    fd, docasny = tempfile.mkstemp(dir=cil.parent, prefix=cil.name + ".", suffix=".part")
    with os.fdopen(fd, "wb") as f:
        f.write(data)
    os.replace(docasny, cil)


def zpracuj_archiv(zip_cesta: Path, slozka: Path) -> list:
    nove = []
    with zipfile.ZipFile(zip_cesta) as z:
        for info in z.infolist():
            m = NAZEV_DNE.match(Path(info.filename).name)
            if not m:
                continue
            den = m.group(1)
            cil = slozka / "surova" / den[:4] / f"kordis_{den}.parquet"
            if cil.exists():
                if cil.stat().st_size != info.file_size:
                    log(slozka, f"varování: {cil.name} už existuje s jinou velikostí "
                                f"({cil.stat().st_size} B, v archivu {info.file_size} B), ponechán původní")
                continue
            data = z.read(info)
            if not (data[:4] == b"PAR1" and data[-4:] == b"PAR1"):
                log(slozka, f"varování: {info.filename} není platný Parquet, přeskočen")
                continue
            uloz_atomicky(data, cil)
            nove.append(den)
        readme = next((i for i in z.infolist() if i.filename.endswith("README.md")), None)
        if readme:
            uloz_atomicky(z.read(readme), slozka / "surova" / "README_KORDIS.md")
    return sorted(nove)


def chybejici_dny(slozka: Path) -> list:
    dny = sorted(NAZEV_DNE.match(p.name).group(1)
                 for p in (slozka / "surova").glob("*/kordis_*.parquet") if NAZEV_DNE.match(p.name))
    if not dny:
        return []
    od, do = dt.date.fromisoformat(dny[0]), dt.date.fromisoformat(dny[-1])
    mame = set(dny)
    return [str(od + dt.timedelta(d)) for d in range((do - od).days + 1)
            if str(od + dt.timedelta(d)) not in mame]


def uloz_gtfs(slozka: Path) -> None:
    """Uloží GTFS jen tehdy, když se liší od posledního uloženého (KORDIS ho mění 1× týdně i častěji)."""
    gdir = slozka / "gtfs"
    gdir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=gdir) as tmp:
        cesta = Path(tmp) / "gtfs.zip"
        stahni(GTFS_URL, cesta, slozka)
        data = cesta.read_bytes()
    otisk = hashlib.sha256(data).hexdigest()
    posledni = sorted(gdir.glob("gtfs_*.zip"))
    if posledni and hashlib.sha256(posledni[-1].read_bytes()).hexdigest() == otisk:
        log(slozka, "GTFS beze změny")
        return
    cil = gdir / f"gtfs_{dt.date.today()}.zip"
    uloz_atomicky(data, cil)
    log(slozka, f"GTFS uloženo jako {cil.name}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", default=os.environ.get("ZPOZDENI_DATA", Path(__file__).parent / "data"),
                    help="kořenová složka dat (výchozí ./data nebo proměnná ZPOZDENI_DATA)")
    ap.add_argument("--gtfs", action="store_true", help="uložit i jízdní řád GTFS, když se změnil")
    a = ap.parse_args()
    slozka = Path(a.data)
    slozka.mkdir(parents=True, exist_ok=True)

    vysledek = 0
    try:
        with tempfile.TemporaryDirectory(dir=slozka) as tmp:
            zip_cesta = Path(tmp) / "archiv.zip"
            stahni(ARCHIV_URL, zip_cesta, slozka)
            nove = zpracuj_archiv(zip_cesta, slozka)
        log(slozka, f"archiv: nové dny {', '.join(nove) if nove else 'žádné'}")
    except Exception as e:  # noqa: BLE001
        log(slozka, f"CHYBA archivu: {e}")
        vysledek = 1

    if a.gtfs:
        try:
            uloz_gtfs(slozka)
        except Exception as e:  # noqa: BLE001
            log(slozka, f"CHYBA GTFS: {e}")
            vysledek = 1

    mezery = chybejici_dny(slozka)
    if mezery:
        log(slozka, f"varování: chybí dny {', '.join(mezery)}")
    stav = {"posledni_beh": dt.datetime.now().isoformat(timespec="seconds"),
            "uspech": vysledek == 0, "chybejici_dny": mezery}
    try:
        uloz_atomicky(json.dumps(stav, ensure_ascii=False, indent=2).encode("utf-8"), slozka / "stav.json")
    except OSError as e:
        log(slozka, f"stav.json nejde zapsat: {e}")
    return vysledek


if __name__ == "__main__":
    sys.exit(main())
