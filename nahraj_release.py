"""Nahraje denní data jako přílohy GitHub Release (trvalé úložiště velkých souborů mimo git).

    python nahraj_release.py --data data --dny nove_dny.txt

- surový soubor KORDIS a průjezdy každého dne -> release `data-RRRR-MM` (jeden release na měsíc),
- jízdní řád GTFS, když se změnil -> release `gtfs` (seznam v agregace/gtfs.csv).
Už nahranou přílohu nepřepisuje. Potřebuje přihlášené `gh` (v GitHub Actions proměnnou GH_TOKEN).
"""
import argparse
import csv
import hashlib
import json
import subprocess
import sys
from pathlib import Path

KOREN = Path(__file__).parent
GTFS_CSV = KOREN / "agregace" / "gtfs.csv"


def gh(*args, check=True):
    return subprocess.run(["gh", *args], check=check, capture_output=True, text=True)


def zajisti_release(tag, titulek, popis):
    r = gh("release", "view", tag, "--json", "assets", check=False)
    if r.returncode == 0:
        return {a["name"] for a in json.loads(r.stdout)["assets"]}
    gh("release", "create", tag, "--title", titulek, "--notes", popis, "--latest=false")
    return set()


def nahraj(tag, soubory, existujici):
    nove = [str(s) for s in soubory if s.exists() and s.name not in existujici]
    if nove:
        gh("release", "upload", tag, *nove)
        print(f"{tag}: nahráno {', '.join(Path(s).name for s in nove)}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data")
    ap.add_argument("--dny", required=True, help="soubor se seznamem dní (RRRR-MM-DD), jeden na řádek")
    a = ap.parse_args()
    data = Path(a.data)
    dny = [d.strip() for d in Path(a.dny).read_text(encoding="utf-8").split() if d.strip()]

    for mesic in sorted({d[:7] for d in dny}):
        tag = f"data-{mesic}"
        existujici = zajisti_release(
            tag, f"Data {mesic}",
            f"Denní data za {mesic}: `kordis_RRRR-MM-DD.parquet` = původní archiv poloh vozidel KORDIS JMK "
            f"(hlášení každého vozidla po ~30 s), `pruchody_RRRR-MM-DD.parquet` = průjezdy zastávkami. "
            f"Popis sloupců v README repozitáře. Zdroj: KORDIS JMK, data.brno.cz.")
        soubory = []
        for d in (d for d in dny if d.startswith(mesic)):
            soubory += [data / "surova" / d[:4] / f"kordis_{d}.parquet",
                        data / "pruchody" / d[:4] / f"pruchody_{d}.parquet"]
        nahraj(tag, soubory, existujici)

    # GTFS jen při změně obsahu
    zname = []
    if GTFS_CSV.exists():
        with open(GTFS_CSV, encoding="utf-8") as f:
            zname = list(csv.DictReader(f))
    otisky = {r["sha256"] for r in zname}
    for z in sorted((data / "gtfs").glob("gtfs_*.zip")):
        otisk = hashlib.sha256(z.read_bytes()).hexdigest()
        if otisk in otisky:
            continue
        existujici = zajisti_release("gtfs", "Jízdní řády GTFS",
                                     "Jízdní řády IDS JMK (KORDIS) ve formátu GTFS, uložené vždy při změně. "
                                     "Slouží k názvům linek a zastávek v daném období.")
        nahraj("gtfs", [z], existujici)
        zname.append({"soubor": z.name, "sha256": otisk})
        otisky.add(otisk)
    GTFS_CSV.parent.mkdir(exist_ok=True)
    with open(GTFS_CSV, "w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=["soubor", "sha256"], lineterminator="\n")
        w.writeheader()
        w.writerows(zname)
    return 0


if __name__ == "__main__":
    sys.exit(main())
