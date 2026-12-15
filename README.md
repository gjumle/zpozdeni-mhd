# Zpoždění MHD v Brně a IDS JMK

Zpoždění vozidel veřejné dopravy v Brně a Jihomoravském kraji (tramvaje, trolejbusy, autobusy MHD,
regionální autobusy, vlaky IDS JMK). Údaje pocházejí z polohy každého vozidla, kterou systém hlásí
zhruba každých 30 s. Hotová řada zpoždění nikde zveřejněná není. Vzniká postupným ukládáním denních
archivů poloh vozidel od KORDIS JMK z otevřených dat města Brna.

- **Zdroj poloh:** [KORDIS – archiv poloh vozidel veřejné dopravy](https://www.arcgis.com/home/item.html?id=c022f917ab5148658bdce5892d8912ce)
  na [data.brno.cz](https://data.brno.cz). Obsahuje vždy jen posledních 7 dní, proto se ukládá průběžně.
- **Číselníky (linky, zastávky):** [jízdní řád IDS JMK ve formátu GTFS](https://data.brno.cz/datasets/379d2e9a7907460c8ca7fda1f3e84328/about)
  ([zdroj KORDIS](https://kordis-jmk.cz/gtfs/gtfs.zip))
- **Trasy úseků na mapě:** [Trasy linek IDS JMK](https://www.arcgis.com/home/item.html?id=791c63fd7190477196de14a05177757c)
  (data.brno.cz, CC BY). Vrstva je sloučené vedení všech linek bez atributů, proto se úsek kreslí jako
  nejkratší cesta po síti mezi zastávkami. Kde linka jede jinudy než nejkratší cestou, je trasa přibližná;
  úseky bez cesty (asi 4 %) jsou rovná čára.
- **Vizualizace „Kde a kdy MHD nabírá zpoždění“:** https://gjumle.github.io/zpozdeni_mhd/vizualizace.html
- **Web s daty ke stažení a kontrolami:** https://gjumle.github.io/zpozdeni_mhd/
- **Denní data (Parquet):** [releases](https://github.com/gjumle/zpozdeni_mhd/releases) `data-RRRR-MM`
- **Sbírá se od:** 4. 12. 2026, denně automaticky (GitHub Actions)

**Obsah:** [Datové sady](#datové-sady) · [Sloupce](#sloupce) · [Na co si dát pozor](#na-co-si-dát-pozor) ·
[Sběr a aktualizace](#sběr-a-aktualizace) · [Kontroly](#kontroly) · [Soubory v repozitáři](#soubory-v-repozitáři) ·
[Jak se data zpracovávají](#jak-se-data-zpracovávají) · [Licence](#licence)

---

## Datové sady

V repozitáři jsou denní agregace (`agregace/`, asi 250 kB za den). Souhrnná CSV (`vystup/`) se z nich
sestavují při každém nasazení webu a stahují se [z webu](https://gjumle.github.io/zpozdeni_mhd/) (v gitu nejsou,
protože se každý den mění celá). Denní data jsou velká (asi 15 MB surových a 3,5 MB průjezdů za den),
proto jsou jako přílohy měsíčních [releasů](https://github.com/gjumle/zpozdeni_mhd/releases) `data-RRRR-MM`.

| Soubor | Co obsahuje | Jeden řádek | Klíč |
|---|---|---|---|
| [`vystup/souhrn.md`](vystup/souhrn.md) | čitelný přehled: typy vozidel, hodiny, nejvíc a nejmíň zpožděné linky | – | – |
| [`zpozdeni_linky.csv`](https://gjumle.github.io/zpozdeni_mhd/zpozdeni_linky.csv) | linky za celé sledované období | typ vozidla × linka | `typ_vozidla` + `linka` |
| [`zpozdeni_linky_dny.csv`](https://gjumle.github.io/zpozdeni_mhd/zpozdeni_linky_dny.csv) | linky po dnech | den × typ vozidla × linka | `datum` + `typ_vozidla` + `linka` |
| [`zpozdeni_linky_hodiny.csv`](https://gjumle.github.io/zpozdeni_mhd/zpozdeni_linky_hodiny.csv) | linky podle hodiny a typu dne | typ vozidla × linka × typ dne × hodina | `typ_vozidla` + `linka` + `typ_dne` + `hodina` |
| [`zpozdeni_typy_hodiny.csv`](https://gjumle.github.io/zpozdeni_mhd/zpozdeni_typy_hodiny.csv) | typy vozidel podle hodiny a typu dne | typ vozidla × typ dne × hodina | `typ_vozidla` + `typ_dne` + `hodina` |
| [`zpozdeni_zastavky.csv`](https://gjumle.github.io/zpozdeni_mhd/zpozdeni_zastavky.csv) | zpoždění při odjezdu ze zastávek se souřadnicemi | zastávka × typ vozidla × část dne | `zastavka_id` + `typ_vozidla` + `obdobi` |
| [`zpozdeni_useky.csv`](https://gjumle.github.io/zpozdeni_mhd/zpozdeni_useky.csv) | změna zpoždění na úsecích mezi po sobě jdoucími zastávkami | úsek (směrově) × typ vozidla × část dne | `z_od` + `z_do` + `typ_vozidla` + `obdobi` |
| [`pokryti_dnu.csv`](https://gjumle.github.io/zpozdeni_mhd/pokryti_dnu.csv) | kontrola úplnosti: záznamy, průjezdy, vozidla, linky, chyby za den | den | `datum` |
| [`pokryti_hodiny.csv`](https://gjumle.github.io/zpozdeni_mhd/pokryti_hodiny.csv) | kontrola výpadků: průjezdy a vozidla za každou hodinu | den × hodina | `datum` + `hodina` |
| release `data-RRRR-MM`: `pruchody_RRRR-MM-DD.parquet` | **průjezdy zastávkami**, hlavní podrobná sada (~320 tis. řádků v pracovní den) | vozidlo projelo zastávku | `vozidlo` + `cas` |
| release `data-RRRR-MM`: `kordis_RRRR-MM-DD.parquet` | původní denní soubory KORDIS beze změny (~1,8 mil. záznamů v pracovní den) | hlášení polohy vozidla | `ID` + `TimeUpdated` |
| release `gtfs`: `gtfs_RRRR-MM-DD.zip` | jízdní řády IDS JMK, uložené při každé změně | – | – |
| [`agregace/RRRR/histogram_RRRR-MM-DD.parquet`](agregace) | počty průjezdů po celých minutách zpoždění (typ vozidla × linka × hodina × zpoždění); z nich se počítají souhrny | – | – |
| `agregace/RRRR/zastavky_…`, `useky_…parquet` | denní součty pro zastávky a úseky (počty, součty zpoždění a nárůstů) | – | – |

- Formát CSV: UTF-8 s BOM (otevře se v Excelu), oddělovač čárka, desetinná tečka.
- Den je kalendářní den v českém čase (00:00–24:00 Europe/Prague), stejně jako soubory KORDIS.
- Stažení všech denních dat za měsíc: `gh release download data-2026-12 -R gjumle/zpozdeni_mhd -D data`.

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
| `median_min` | medián zpoždění v celých minutách |
| `p90_min` | 90. percentil v celých minutách: 9 z 10 průjezdů mělo zpoždění nejvýš tolik minut |
| `podil_nad_3_min` | podíl průjezdů se zpožděním aspoň 3 minuty (0–1) |
| `obdobi` | část dne: `ranní špička` (6–9 h), `odpolední špička` (14–18 h), `ostatní` |
| `zastavka_id`, `nazev`, `lat`, `lon` | zastávky: číslo uzlu KORDIS, název a souřadnice (průměr nástupišť z GTFS) |
| `z_od`, `nazev_od`, `z_do`, `nazev_do` | úseky: výchozí a cílová zastávka (po sobě projeté téhož kurzu, mezi odjezdy 10 s až 20 min) |
| `jizd`, `narust_min` | počet jízd úsekem a průměrná změna zpoždění na jízdu (kladná = vozidla nabírají, záporná = dohánějí; jízdy se změnou mimo −15 až 30 min vynechány) |
| `podil_nabral`, `doba_jizdy_s` | podíl jízd, při kterých zpoždění vzrostlo aspoň o 1 min, a průměrná doba mezi odjezdy v sekundách |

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
(kopie vzniká v `data/surova/README_KORDIS.md`): `ID`, `VType`, `LineID`, `Course`, `Delay`, `LastStopID`, `FinalStopID`,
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

Workflow [`.github/workflows/aktualizace.yml`](.github/workflows/aktualizace.yml) běží **každý den** (6:40 UTC
a pro jistotu znovu odpoledne):

1. `stahni_archiv.py --gtfs` stáhne archiv KORDIS (ZIP asi 90 MB, posledních 7 dní) a aktuální GTFS.
   Při výpadku sítě nebo zdroje opakuje 6× s rostoucí prodlevou.
2. `zpracuj_data.py` zpracuje dny, které ještě nemají histogram v `agregace/`, a přepočítá souhrny ve `vystup/`
   ze všech dní. `trasy_useku.py` pak dopočítá trasy po síti linek pro úseky, které ještě trasu nemají.
3. `nahraj_release.py` nahraje surové soubory a průjezdy nových dní do releasu `data-RRRR-MM` a změněný
   jízdní řád do releasu `gtfs`. Už nahrané přílohy nepřepisuje.
4. Agregace a souhrny commitne rovnou do `main` (denní pull requesty by se hromadily; data jsou
   kontrolovaná na webu). Pak workflow [`pages.yml`](.github/workflows/pages.yml) přestaví web.

Archiv drží jen 7 dní, takže **výpadek workflow do týdne nevadí**: další běh chybějící dny doplní.
Když stahování nebo zpracování selže, workflow založí (nebo doplní) **issue** se štítkem `vypadek-sberu`.
Po dalším úspěšném běhu se issue samo zavře.
Na úplnost dnů a výpadky v průběhu dne upozorní [přehled kontrol](https://gjumle.github.io/zpozdeni_mhd/kontrola.html).

**Lokálně** (Python 3.12+):

```bash
pip install -r requirements.txt
python stahni_archiv.py --gtfs      # stáhne, co chybí (jen standardní knihovna)
python zpracuj_data.py              # nové dny do agregace/, souhrny do vystup/
python zpracuj_data.py --souhrny    # jen souhrny z agregace/ (bez denních dat), stejně jako při nasazení
python web.py                       # kontroly, vizualizace a web do _site/
```

Složka dat je `data/` vedle skriptů (není v gitu). Jinou nastavíš přepínačem `--data` nebo proměnnou
prostředí `ZPOZDENI_DATA`. Celou řadu průjezdů od začátku lze stáhnout z releasů (viz výše) a přepočítat
přes `zpracuj_data.py --znovu`.

## Kontroly

`kontrola.py` sestaví [`kontrola.html`](https://gjumle.github.io/zpozdeni_mhd/kontrola.html) jen ze souhrnů ve `vystup/`:

| Kontrola | Co znamená problém |
|---|---|
| **Souvislá řada dnů**: žádný den od začátku sběru nechybí | workflow neběželo déle než 7 dní, den je ztracený |
| **Aktuálnost**: poslední den nejvýš 2 dny před sestavením webu | stahování neběží nebo KORDIS archiv neaktualizuje |
| **Objem dat ve dnech**: průjezdy do ±15 % od mediánu stejného typu dne | výpadek zdroje během dne nebo mimořádný provoz |
| **Výpadky během dne**: mezi 5. a 23. hodinou aspoň 50 % obvyklých průjezdů | zdroj v té hodině nehlásil polohy |
| **Nesmyslná zpoždění**: podíl hodnot mimo −30 až 120 min pod 0,2 % za den | chyba ve zdroji |
| **Názvy linek a zastávek**: pod 1 % průjezdů bez názvu z GTFS | změnil se číselník nebo formát ID |

## Soubory v repozitáři

| Soubor | Účel |
|---|---|
| `stahni_archiv.py` | stažení archivu KORDIS a GTFS, uložení nových dní, kontrola mezer (bez závislostí) |
| `zpracuj_data.py` | průjezdy zastávkami, denní histogramy do `agregace/`, souhrny do `vystup/` |
| `nahraj_release.py` | nahrání denních dat a GTFS do GitHub Releases |
| `kontrola.py` | přehled kontrol (`vystup/kontrola.html`) |
| `web.py` | web pro GitHub Pages (`_site/`) |
| `trasy_useku.py` | trasy úseků po síti linek IDS JMK pro mapu (`agregace/useky_trasy.json`, jen nové úseky) |
| `vizualizace.py` | stránka `vizualizace.html` (grafy, mapa úseků a zastávek, linky) a její data `data/viz.json` |
| `agregace/` | denní histogramy (asi 40 kB za den), `pokryti_dnu.csv`, `pokryti_hodiny.csv`, `gtfs.csv` (nahrané jízdní řády) |
| `vystup/` | `souhrn.md`; CSV se sestavují při nasazení webu (nejsou v gitu) |

## Jak se data zpracovávají

1. Každé vozidlo hlásí asi každých 30 s polohu, linku, kurz, poslední projetou zastávku a zpoždění.
   Jeden pracovní den má asi 1,8 mil. hlášení od 1 650 vozidel na 340 linkách.
2. Hlášení se seřadí podle vozidla a času. **Průjezd** je první hlášení, ve kterém se u vozidla změní linka,
   kurz nebo poslední zastávka. Zpoždění tohoto hlášení je zpoždění při odjezdu z dané zastávky.
3. Linky a zastávky dostanou názvy z GTFS uloženého nejpozději v daný den (`L{LineID}D99` → `route_short_name`,
   `U{LastStopID}Z*` → `stop_name`).
4. Zpoždění mimo −30 až 120 min se označí jako neplatné.
5. Platné průjezdy se za každý den sečtou do histogramu: typ vozidla × linka × hodina × zpoždění v celých minutách
   → počet. Z histogramů všech dní se spočítají souhrny (průměr, medián, 90. percentil, podíl ≥ 3 min) přesně,
   bez nutnosti držet všechny průjezdy.

Ve zdroji je i živý proud poloh (WebSocket `wss://gis.brno.cz/geoevent/ws/services/Kordis_stream/StreamServer/subscribe`,
stejné atributy, hlášení každého vozidla po 30 s) a GTFS Realtime (`https://kordis-jmk.cz/gtfs/gtfsReal.dat`,
obsahuje `trip_id`). Archiv obsahuje totéž co proud, proto se proud neukládá. GTFS Realtime by se hodil
pro budoucí párování se spoji.

## Licence

Kód: MIT (viz [LICENSE](LICENSE)). Data: zdrojem je KORDIS JMK, a.s., zveřejňuje je statutární město Brno
na data.brno.cz. U položky archivu poloh licence vyplněná není. Související položky KORDIS na data.brno.cz
(GTFS, zastávky, trasy linek) jsou pod licencí **CC BY 4.0**, takže při dalším zveřejnění uváděj zdroj
„KORDIS JMK, data.brno.cz“.
