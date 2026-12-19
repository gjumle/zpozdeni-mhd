# Souhrn zpoždění – 2026-12-04 až 2026-12-17

Vytvořeno skriptem `zpracuj_data.py` ze 14 dní. Jednotkou je **průjezd vozidla zastávkou** (zpoždění hlášené při odjezdu z poslední zastávky), zpoždění v celých minutách, „zpožděný“ = aspoň 3 min.

## Podle typu vozidla

| typ_vozidla | pruchodu | prumer_min | median_min | p90_min | podil_nad_3_min |
|---|---|---|---|---|---|
| tramvaj | 861176 | 0.98 | 0 | 3 | 12.0% |
| trolejbus | 433725 | 1.18 | 1 | 3 | 14.3% |
| regionální autobus | 1385959 | 1.63 | 1 | 4 | 22.7% |
| autobus MHD | 1037914 | 1.65 | 1 | 4 | 21.2% |
| vlak | 133669 | 1.91 | 0 | 5 | 20.4% |

## Brněnská MHD – průměrné zpoždění podle hodiny (pracovní dny)

Hodiny s méně než 200 průjezdy jsou prázdné.

| hodina | tramvaj | trolejbus | autobus MHD |
|---:|---:|---:|---:|
| 0 |  |  | 1.10 |
| 1 |  |  | 0.78 |
| 2 |  |  | 0.71 |
| 3 |  |  | 0.94 |
| 4 | 0.22 | 0.24 | 1.15 |
| 5 | 0.58 | 0.53 | 1.14 |
| 6 | 0.72 | 0.70 | 0.96 |
| 7 | 1.15 | 1.49 | 1.75 |
| 8 | 1.17 | 1.99 | 2.19 |
| 9 | 0.95 | 0.94 | 1.29 |
| 10 | 0.86 | 0.81 | 1.14 |
| 11 | 0.82 | 0.82 | 1.16 |
| 12 | 0.96 | 0.84 | 1.31 |
| 13 | 1.00 | 1.02 | 1.67 |
| 14 | 1.17 | 1.44 | 2.18 |
| 15 | 1.34 | 2.10 | 3.52 |
| 16 | 1.53 | 2.33 | 3.82 |
| 17 | 1.43 | 1.57 | 2.43 |
| 18 | 1.15 | 1.17 | 1.30 |
| 19 | 1.01 | 0.96 | 1.42 |
| 20 | 0.79 | 0.81 | 1.01 |
| 21 | 0.83 | 1.13 | 1.16 |
| 22 | 0.60 | 0.74 | 1.05 |
| 23 | 0.77 | 0.50 | 1.78 |

## Brněnská MHD – nejvíc zpožděné linky (aspoň 500 průjezdů)

| typ_vozidla | linka | pruchodu | prumer_min | p90_min | podil_nad_3_min |
|---|---|---|---|---|---|
| autobus MHD | E50 | 11462 | 3.45 | 9 | 35.1% |
| autobus MHD | 69 | 33176 | 3.3 | 10 | 37.7% |
| tramvaj | H4 | 859 | 2.86 | 13 | 20.6% |
| autobus MHD | 84 | 54571 | 2.84 | 8 | 35.4% |
| autobus MHD | 67 | 58705 | 2.71 | 7 | 39.0% |
| autobus MHD | 44 | 55988 | 2.38 | 6 | 32.8% |
| autobus MHD | 49 | 46219 | 2.29 | 6 | 33.1% |
| autobus MHD | 47 | 6887 | 2.02 | 5 | 30.1% |
| autobus MHD | 77 | 25389 | 1.97 | 5 | 25.5% |
| autobus MHD | N95 | 10798 | 1.92 | 4 | 29.7% |
| autobus MHD | 600 | 6095 | 1.79 | 4 | 22.8% |
| autobus MHD | 211 | 2570 | 1.79 | 3 | 13.1% |
| autobus MHD | 40 | 22761 | 1.74 | 4 | 24.1% |
| autobus MHD | N93 | 16375 | 1.74 | 4 | 26.2% |
| autobus MHD | N98 | 16379 | 1.74 | 4 | 26.3% |

## Brněnská MHD – nejpřesnější linky (aspoň 500 průjezdů)

| typ_vozidla | linka | pruchodu | prumer_min | p90_min | podil_nad_3_min |
|---|---|---|---|---|---|
| autobus MHD | 39 | 574 | 0.35 | 1 | 3.8% |
| autobus MHD | 66 | 4073 | 0.35 | 1 | 2.6% |
| trolejbus | 35 | 6391 | 0.35 | 1 | 0.7% |
| autobus MHD | 35 | 606 | 0.39 | 1 | 2.3% |
| tramvaj | 181 | 2516 | 0.45 | 2 | 5.0% |
| autobus MHD | 302 | 1103 | 0.45 | 1 | 4.3% |
| trolejbus | 39 | 12305 | 0.46 | 1 | 3.8% |
| trolejbus | 32 | 15706 | 0.5 | 2 | 2.5% |
| autobus MHD | 36 | 720 | 0.51 | 2 | 3.8% |
| autobus MHD | 37 | 1785 | 0.57 | 2 | 3.6% |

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
| 2026-12-17 | pracovní den | 1757263 | 322779 | 1690 | 340 | 52 |
