# Souhrn zpoždění – 2026-12-04 až 2026-12-16

Vytvořeno skriptem `zpracuj_data.py` ze 13 dní. Jednotkou je **průjezd vozidla zastávkou** (zpoždění hlášené při odjezdu z poslední zastávky), zpoždění v celých minutách, „zpožděný“ = aspoň 3 min.

## Podle typu vozidla

| typ_vozidla | pruchodu | prumer_min | median_min | p90_min | podil_nad_3_min |
|---|---|---|---|---|---|
| tramvaj | 790554 | 0.98 | 0 | 3 | 11.8% |
| trolejbus | 397694 | 1.17 | 1 | 3 | 14.0% |
| regionální autobus | 1261773 | 1.63 | 1 | 4 | 22.7% |
| autobus MHD | 956552 | 1.64 | 1 | 4 | 21.0% |
| vlak | 123143 | 1.94 | 1 | 5 | 20.7% |

## Brněnská MHD – průměrné zpoždění podle hodiny (pracovní dny)

Hodiny s méně než 200 průjezdy jsou prázdné.

| hodina | tramvaj | trolejbus | autobus MHD |
|---:|---:|---:|---:|
| 0 |  |  | 1.07 |
| 1 |  |  | 0.76 |
| 2 |  |  | 0.69 |
| 3 |  |  | 0.94 |
| 4 | 0.23 | 0.21 | 1.16 |
| 5 | 0.58 | 0.54 | 1.14 |
| 6 | 0.72 | 0.71 | 0.97 |
| 7 | 1.15 | 1.49 | 1.76 |
| 8 | 1.19 | 1.97 | 2.15 |
| 9 | 0.98 | 0.94 | 1.23 |
| 10 | 0.86 | 0.78 | 1.10 |
| 11 | 0.81 | 0.80 | 1.12 |
| 12 | 0.91 | 0.83 | 1.26 |
| 13 | 1.00 | 1.01 | 1.66 |
| 14 | 1.16 | 1.45 | 2.19 |
| 15 | 1.35 | 2.10 | 3.55 |
| 16 | 1.52 | 2.30 | 3.87 |
| 17 | 1.44 | 1.60 | 2.46 |
| 18 | 1.13 | 1.18 | 1.30 |
| 19 | 0.94 | 0.96 | 1.44 |
| 20 | 0.76 | 0.80 | 0.99 |
| 21 | 0.82 | 1.13 | 1.13 |
| 22 | 0.60 | 0.76 | 1.06 |
| 23 | 0.80 | 0.50 | 1.73 |

## Brněnská MHD – nejvíc zpožděné linky (aspoň 500 průjezdů)

| typ_vozidla | linka | pruchodu | prumer_min | p90_min | podil_nad_3_min |
|---|---|---|---|---|---|
| autobus MHD | E50 | 10313 | 3.49 | 9 | 34.7% |
| autobus MHD | 69 | 30481 | 3.05 | 9 | 35.5% |
| tramvaj | H4 | 803 | 2.87 | 13 | 20.7% |
| autobus MHD | 84 | 50275 | 2.82 | 8 | 34.8% |
| autobus MHD | 67 | 54274 | 2.68 | 7 | 38.4% |
| autobus MHD | 44 | 51570 | 2.4 | 6 | 32.6% |
| autobus MHD | 49 | 42391 | 2.32 | 6 | 33.1% |
| autobus MHD | 47 | 6192 | 2.05 | 5 | 30.8% |
| autobus MHD | 77 | 23108 | 1.96 | 5 | 25.0% |
| autobus MHD | N95 | 10097 | 1.94 | 4 | 30.1% |
| autobus MHD | 211 | 2312 | 1.83 | 4 | 13.5% |
| autobus MHD | 600 | 5563 | 1.76 | 4 | 21.8% |
| autobus MHD | 40 | 21065 | 1.74 | 4 | 24.0% |
| autobus MHD | N93 | 15310 | 1.74 | 4 | 26.2% |
| autobus MHD | N98 | 15296 | 1.74 | 4 | 26.2% |

## Brněnská MHD – nejpřesnější linky (aspoň 500 průjezdů)

| typ_vozidla | linka | pruchodu | prumer_min | p90_min | podil_nad_3_min |
|---|---|---|---|---|---|
| autobus MHD | 66 | 3665 | 0.34 | 1 | 2.7% |
| autobus MHD | 39 | 574 | 0.35 | 1 | 3.8% |
| trolejbus | 35 | 5719 | 0.35 | 1 | 0.7% |
| autobus MHD | 35 | 573 | 0.38 | 1 | 2.1% |
| autobus MHD | 302 | 1023 | 0.44 | 1 | 4.0% |
| tramvaj | 181 | 2516 | 0.45 | 2 | 5.0% |
| trolejbus | 39 | 11289 | 0.46 | 1 | 3.7% |
| trolejbus | 32 | 14365 | 0.51 | 2 | 2.6% |
| autobus MHD | 36 | 629 | 0.52 | 2 | 3.5% |
| autobus MHD | 37 | 1737 | 0.56 | 2 | 3.3% |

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
| 2026-12-16 | pracovní den | 1762611 | 323240 | 1690 | 340 | 56 |
