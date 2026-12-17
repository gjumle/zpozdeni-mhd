# Souhrn zpoždění – 2026-12-04 až 2026-12-15

Vytvořeno skriptem `zpracuj_data.py` ze 12 dní. Jednotkou je **průjezd vozidla zastávkou** (zpoždění hlášené při odjezdu z poslední zastávky), zpoždění v celých minutách, „zpožděný“ = aspoň 3 min.

## Podle typu vozidla

| typ_vozidla | pruchodu | prumer_min | median_min | p90_min | podil_nad_3_min |
|---|---|---|---|---|---|
| tramvaj | 719538 | 0.97 | 0 | 3 | 11.7% |
| trolejbus | 363275 | 1.16 | 1 | 3 | 13.9% |
| regionální autobus | 1137057 | 1.63 | 1 | 4 | 22.7% |
| autobus MHD | 873914 | 1.64 | 1 | 4 | 21.0% |
| vlak | 112748 | 1.97 | 1 | 5 | 20.9% |

## Brněnská MHD – průměrné zpoždění podle hodiny (pracovní dny)

Hodiny s méně než 200 průjezdy jsou prázdné.

| hodina | tramvaj | trolejbus | autobus MHD |
|---:|---:|---:|---:|
| 0 |  |  | 1.08 |
| 1 |  |  | 0.74 |
| 2 |  |  | 0.66 |
| 3 |  |  | 0.92 |
| 4 | 0.24 | 0.21 | 1.18 |
| 5 | 0.59 | 0.54 | 1.16 |
| 6 | 0.73 | 0.71 | 0.98 |
| 7 | 1.16 | 1.49 | 1.80 |
| 8 | 1.22 | 2.00 | 2.19 |
| 9 | 0.97 | 0.94 | 1.23 |
| 10 | 0.85 | 0.77 | 1.11 |
| 11 | 0.79 | 0.79 | 1.12 |
| 12 | 0.89 | 0.84 | 1.28 |
| 13 | 1.00 | 1.01 | 1.65 |
| 14 | 1.16 | 1.46 | 2.15 |
| 15 | 1.34 | 2.10 | 3.58 |
| 16 | 1.51 | 2.24 | 3.94 |
| 17 | 1.46 | 1.59 | 2.49 |
| 18 | 1.15 | 1.20 | 1.33 |
| 19 | 0.96 | 0.98 | 1.47 |
| 20 | 0.78 | 0.81 | 1.00 |
| 21 | 0.83 | 1.18 | 1.13 |
| 22 | 0.60 | 0.80 | 1.05 |
| 23 | 0.85 | 0.54 | 1.73 |

## Brněnská MHD – nejvíc zpožděné linky (aspoň 500 průjezdů)

| typ_vozidla | linka | pruchodu | prumer_min | p90_min | podil_nad_3_min |
|---|---|---|---|---|---|
| autobus MHD | E50 | 9163 | 3.64 | 9 | 35.6% |
| autobus MHD | 69 | 27814 | 2.96 | 9 | 34.2% |
| tramvaj | H4 | 747 | 2.86 | 13 | 20.3% |
| autobus MHD | 84 | 46046 | 2.76 | 8 | 34.1% |
| autobus MHD | 67 | 49852 | 2.62 | 7 | 37.8% |
| autobus MHD | 44 | 47242 | 2.41 | 6 | 32.6% |
| autobus MHD | 49 | 38586 | 2.39 | 6 | 34.2% |
| autobus MHD | 47 | 5484 | 2.08 | 5 | 31.4% |
| autobus MHD | N95 | 9406 | 1.95 | 4 | 30.6% |
| autobus MHD | 77 | 20807 | 1.95 | 5 | 24.7% |
| autobus MHD | 211 | 2049 | 1.85 | 4 | 13.7% |
| autobus MHD | N93 | 14253 | 1.76 | 4 | 26.8% |
| autobus MHD | N98 | 14220 | 1.76 | 4 | 26.8% |
| autobus MHD | 40 | 19369 | 1.75 | 4 | 23.9% |
| autobus MHD | 600 | 5007 | 1.75 | 4 | 21.2% |

## Brněnská MHD – nejpřesnější linky (aspoň 500 průjezdů)

| typ_vozidla | linka | pruchodu | prumer_min | p90_min | podil_nad_3_min |
|---|---|---|---|---|---|
| trolejbus | 35 | 5102 | 0.34 | 1 | 0.7% |
| autobus MHD | 66 | 3270 | 0.35 | 1 | 2.8% |
| tramvaj | 181 | 2516 | 0.45 | 2 | 5.0% |
| autobus MHD | 302 | 942 | 0.45 | 1 | 4.0% |
| trolejbus | 39 | 10358 | 0.46 | 1 | 3.7% |
| trolejbus | 32 | 13041 | 0.48 | 1 | 2.2% |
| autobus MHD | 36 | 574 | 0.55 | 2 | 3.8% |
| autobus MHD | 37 | 1659 | 0.57 | 2 | 3.3% |
| autobus MHD | 54 | 12239 | 0.6 | 2 | 6.5% |
| autobus MHD | 57 | 45316 | 0.65 | 2 | 6.1% |

## Pokrytí dnů

| datum | typ_dne | zaznamu | pruchodu | vozidel | linek | neplatnych_zpozdeni |
|---|---|---|---|---|---|---|
| 2026-12-04 | pracovní den | 1781535 | 323527 | 1660 | 342 | 84 |
| 2026-12-05 | sobota | 853081 | 168272 | 984 | 287 | 47 |
| 2026-12-06 | neděle a svátek | 841461 | 167077 | 977 | 288 | 46 |
| 2026-12-07 | pracovní den | 1761515 | 322657 | 1649 | 339 | 38 |
| 2026-12-08 | pracovní den | 1768347 | 322914 | 1662 | 340 | 149 |
| 2026-12-09 | pracovní den | 1775574 | 322055 | 1665 | 339 | 117 |
| 2026-12-10 | pracovní den | 1770253 | 322005 | 1648 | 339 | 51 |
| 2026-12-11 | pracovní den | 1769149 | 323097 | 1650 | 339 | 39 |
| 2026-12-12 | sobota | 845196 | 166060 | 988 | 284 | 36 |
| 2026-12-13 | neděle a svátek | 838655 | 165644 | 962 | 282 | 36 |
| 2026-12-14 | pracovní den | 1758101 | 321627 | 1640 | 339 | 74 |
| 2026-12-15 | pracovní den | 1519815 | 282428 | 1630 | 340 | 114 |
