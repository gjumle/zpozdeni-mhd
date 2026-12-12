# Zpoždění MHD v Brně a IDS JMK

Zpoždění vozidel veřejné dopravy v Brně a Jihomoravském kraji (tramvaje, trolejbusy, autobusy MHD,
regionální autobusy, vlaky IDS JMK). Údaje pocházejí z polohy každého vozidla, kterou systém hlásí
zhruba každých 30 s. Hotová řada zpoždění nikde zveřejněná není. Vzniká postupným ukládáním denních
archivů poloh vozidel od KORDIS JMK z otevřených dat města Brna.

- **Zdroj poloh:** [KORDIS – archiv poloh vozidel veřejné dopravy](https://www.arcgis.com/home/item.html?id=c022f917ab5148658bdce5892d8912ce)
  na [data.brno.cz](https://data.brno.cz). Obsahuje vždy jen posledních 7 dní, proto se ukládá průběžně.
- **Číselníky (linky, zastávky):** [jízdní řád IDS JMK ve formátu GTFS](https://data.brno.cz/datasets/379d2e9a7907460c8ca7fda1f3e84328/about)
  ([zdroj KORDIS](https://kordis-jmk.cz/gtfs/gtfs.zip))
- **Sbírá se od:** 4. 12. 2026

**Obsah:** [Datové sady](#datové-sady) · [Sloupce](#sloupce) · [Na co si dát pozor](#na-co-si-dát-pozor) ·
[Sběr a aktualizace](#sběr-a-aktualizace) · [Soubory v repozitáři](#soubory-v-repozitáři) ·
[Jak se data zpracovávají](#jak-se-data-zpracovávají) · [Licence](#licence)

---

## Datové sady

V repozitáři jsou souhrny (malé CSV). Denní data jsou velká (asi 15 MB surových a 4 MB průjezdů za den),
proto v repozitáři nejsou a leží ve složce dat (`data/`, na NAS).

| Soubor | Co obsahuje | Jeden řádek | Klíč |
|---|---|---|---|
| [`vystup/souhrn.md`](vystup/souhrn.md) | čitelný přehled: typy vozidel, hodiny, nejvíc a nejmíň zpožděné linky | – | – |
| [`vystup/zpozdeni_linky.csv`](vystup/zpozdeni_linky.csv) | linky za celé sledované období | typ vozidla × linka | `typ_vozidla` + `linka` |
| [`vystup/zpozdeni_linky_dny.csv`](vystup/zpozdeni_linky_dny.csv) | linky po dnech | den × typ vozidla × linka | `datum` + `typ_vozidla` + `linka` |
| [`vystup/zpozdeni_linky_hodiny.csv`](vystup/zpozdeni_linky_hodiny.csv) | linky podle hodiny a typu dne | typ vozidla × linka × typ dne × hodina | `typ_vozidla` + `linka` + `typ_dne` + `hodina` |
| [`vystup/zpozdeni_typy_hodiny.csv`](vystup/zpozdeni_typy_hodiny.csv) | typy vozidel podle hodiny a typu dne | typ vozidla × typ dne × hodina | `typ_vozidla` + `typ_dne` + `hodina` |
| [`vystup/pokryti_dnu.csv`](vystup/pokryti_dnu.csv) | kontrola úplnosti: záznamy, průjezdy, vozidla, linky za den | den | `datum` |
| `data/pruchody/RRRR/pruchody_RRRR-MM-DD.parquet` | **průjezdy zastávkami**, hlavní podrobná sada (~320 tis. řádků v pracovní den) | vozidlo projelo zastávku | `vozidlo` + `cas` |
| `data/surova/RRRR/kordis_RRRR-MM-DD.parquet` | původní denní soubory KORDIS beze změny (~1,8 mil. záznamů v pracovní den) | hlášení polohy vozidla | `ID` + `TimeUpdated` |

- Formát CSV: UTF-8 s BOM (otevře se v Excelu), oddělovač čárka, desetinná tečka.
- Den je kalendářní den v českém čase (00:00–24:00 Europe/Prague), stejně jako soubory KORDIS.

## Sloupce

### Souhrny (`vystup/zpozdeni_*.csv`)

| Sloupec | Význam |
|---|---|
| `datum` | den `RRRR-MM-DD` |
| `typ_dne` | `pracovní den`, `sobota`, `neděle a svátek` (státní svátky ČR včetně Velikonoc) |
| `hodina` | hodina průjezdu 0–23, český čas |
| `typ_vozidla` | `tramvaj`, `trolejbus`, `autobus MHD` (vozidla DPMB), `regionální autobus`, `vlak` |
| `linka` | označení linky z jízdního řádu (`1`, `30`, `E50`, `N89`, `S2`…) |
| `pruchodu` | počet průjezdů zastávkami s platným zpožděním |
| `prumer_min` | průměrné zpoždění v minutách |
| `median_min` | medián zpoždění v minutách |
| `p90_min` | 90. percentil: 9 z 10 průjezdů mělo zpoždění nejvýš tolik minut |
| `podil_nad_3_min` | podíl průjezdů se zpožděním aspoň 3 minuty (0–1) |

### Průjezdy (`pruchody_*.parquet`)

| Sloupec | Význam |
|---|---|
| `cas` | čas, kdy vozidlo poprvé nahlásilo tuto zastávku jako poslední projetou (český čas, bez časové zóny) |
| `vozidlo` | číslo vozidla. U DPMB evidenční číslo (tramvaje 1xxx, autobusy 2xxx/6xxx/7xxx, trolejbusy 3xxx), u ostatních dopravců interní číslo KORDIS (pětimístné) |
| `typ_vozidla` | viz výše |
| `linka`, `linka_id` | označení linky a její číselný identifikátor KORDIS (`route_id` v GTFS je `L{linka_id}D99`) |
| `kurz` | kurz (oběh), označení služby vozidla na lince, např. `00101` = linka 1, kurz 01. Jeden kurz jede za den víc spojů |
| `trasa_id` | identifikátor trasy nebo varianty trasy (KORDIS) |
| `zastavka_id`, `zastavka` | poslední projetá zastávka: číslo uzlu KORDIS (v GTFS `U{zastavka_id}Z…`) a název |
| `cil_id`, `cil` | cílová zastávka spoje |
| `zpozdeni_min` | zpoždění v celých minutách, jak ho hlásí dispečink |
| `platne` | `False` u nesmyslných hodnot (méně než −30 nebo víc než 120 min), souhrny je vynechávají |
| `nizkopodlazni` | nízkopodlažní vozidlo |
| `lat`, `lng` | poloha vozidla v okamžiku hlášení (WGS 84) |

Surové soubory mají sloupce podle [dokumentace KORDIS](https://www.arcgis.com/home/item.html?id=c022f917ab5148658bdce5892d8912ce)
(kopie v `data/surova/README_KORDIS.md`): `ID`, `VType`, `LineID`, `Course`, `Delay`, `LastStopID`, `FinalStopID`,
`TimeUpdated` (UTC), souřadnice `LatE6`/`LngE6` v miliontinách stupně atd.

## Na co si dát pozor

- **Zpoždění je v celých minutách a téměř nikdy není záporné.** Dispečink předjetí jízdního řádu
  prakticky nehlásí. Průměr proto odpovídá průměrnému zpoždění, ne průměrné odchylce od jízdního řádu.
- **Jednotkou souhrnů je průjezd zastávkou, ne spoj.** Dlouhé linky s mnoha zastávkami mají víc průjezdů.
  Průměr linky je průměr přes všechny její zastávky a spoje. Stání na konečné se počítá jen jednou
  (první hlášení zastávky), takže čekání vozidla průměr nezkresluje.
- **Spoj (trip) v archivu není.** Je tu kurz (oběh vozidla) a cílová zastávka. Spárovat průjezd s konkrétním
  spojem jízdního řádu GTFS by šlo podle linky, kurzu, zastávky a času. Zatím se to nedělá.
- **Příští zastávka v archivu není**, jen poslední projetá a cílová.
- **`typ_vozidla` je typ vozidla, ne linky.** Na některých regionálních linkách jezdí autobusy DPMB
  (linky 211, 302, 600 apod. jsou proto u „autobus MHD“). Při náhradní dopravě má linka víc typů.
- Chybné hodnoty (asi 0,03 % průjezdů, hlavně ±540 min) jsou v průjezdech ponechané a označené `platne = False`.
- Asi 0,3 % zastávek nemá název: jde o uzly mimo GTFS, hlavně železniční stanice mimo kraj.
- Archiv se aktualizuje denně kolem 5:30, ale může den zaostat: 12. 12. obsahoval dny 4.–10. 12.
- Den, který z archivu vypadne dřív, než ho skript uloží, už nejde získat (proto denní stahování, viz níže).

## Sběr a aktualizace

`stahni_archiv.py` stáhne archiv (ZIP asi 90 MB) a uloží dny, které ve složce dat ještě nejsou. Při výpadku
sítě nebo zdroje to zkouší znovu (6 pokusů s rostoucí prodlevou, celkem asi 30 min). Pak skončí s chybovým
kódem a další den to zkusí znovu. Díky sedmidennímu oknu výpadek do týdne nevadí. S přepínačem `--gtfs` uloží
i jízdní řád GTFS, když se od posledního liší, aby zůstaly názvy zastávek platné v daném období.

**Trvalé spouštění** (Synology NAS, záložně Plánovač úloh Windows na PC i notebooku): viz [SPUSTENI.md](SPUSTENI.md).

**Lokálně** (Python 3.12+):

```bash
pip install -r requirements.txt
python stahni_archiv.py --gtfs      # stáhne, co chybí (jen standardní knihovna)
python zpracuj_data.py              # průjezdy + vystup/*.csv a souhrn.md (asi 30 s za týden)
```

Složka dat je `data/` vedle skriptů. Jinou nastavíš přepínačem `--data` nebo proměnnou prostředí `ZPOZDENI_DATA`.

Struktura složky dat:

```
data/
  surova/RRRR/kordis_RRRR-MM-DD.parquet   denní soubory KORDIS beze změny
  surova/README_KORDIS.md                 dokumentace z archivu
  gtfs/gtfs_RRRR-MM-DD.zip                jízdní řády (uložené při změně)
  pruchody/RRRR/pruchody_RRRR-MM-DD.parquet
  log/stahovani.log                       průběh stahování
  stav.json                               poslední běh, úspěch, chybějící dny
```

## Soubory v repozitáři

| Soubor | Účel |
|---|---|
| `stahni_archiv.py` | stažení archivu KORDIS a GTFS, uložení nových dní, kontrola mezer (bez závislostí, běží i na NAS) |
| `zpracuj_data.py` | průjezdy zastávkami z denních souborů, souhrny do `vystup/` |
| `planovac.ps1` | registrace denní úlohy v Plánovači úloh Windows |
| `SPUSTENI.md` | návod na trvalé spouštění (Synology NAS, Windows) |
| `vystup/` | souhrny |

## Jak se data zpracovávají

1. Každé vozidlo hlásí asi každých 30 s polohu, linku, kurz, poslední projetou zastávku a zpoždění.
   Jeden pracovní den má asi 1,8 mil. hlášení od 1 650 vozidel na 340 linkách.
2. Hlášení se seřadí podle vozidla a času. **Průjezd** je první hlášení, ve kterém se u vozidla změní linka,
   kurz nebo poslední zastávka. Zpoždění tohoto hlášení je zpoždění při odjezdu z dané zastávky.
3. Linky a zastávky dostanou názvy z GTFS uloženého nejpozději v daný den (`L{LineID}D99` → `route_short_name`,
   `U{LastStopID}Z*` → `stop_name`).
4. Zpoždění mimo −30 až 120 min se označí jako neplatné.
5. Platné průjezdy se agregují po linkách, dnech, hodinách a typech dne.

Ve zdroji je i živý proud poloh (WebSocket `wss://gis.brno.cz/geoevent/ws/services/Kordis_stream/StreamServer/subscribe`,
stejné atributy, hlášení každého vozidla po 30 s) a GTFS Realtime (`https://kordis-jmk.cz/gtfs/gtfsReal.dat`,
obsahuje `trip_id`). Archiv obsahuje totéž co proud, proto se proud neukládá. GTFS Realtime by se hodil
pro budoucí párování se spoji.

## Licence

Kód: MIT (viz [LICENSE](LICENSE)). Data: zdrojem je KORDIS JMK, a.s., zveřejňuje je statutární město Brno
na data.brno.cz. U položky archivu poloh licence vyplněná není. Související položky KORDIS na data.brno.cz
(GTFS, zastávky, trasy linek) jsou pod licencí **CC BY 4.0**, takže při dalším zveřejnění uváděj zdroj
„KORDIS JMK, data.brno.cz“.
