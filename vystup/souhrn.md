# Souhrn zpoždění – 2026-12-04 až 2026-12-11

Vytvořeno skriptem `zpracuj_data.py` ze 8 dní. Jednotkou je **průjezd vozidla zastávkou** (zpoždění hlášené při odjezdu z poslední zastávky), zpoždění v celých minutách, „zpožděný“ = aspoň 3 min.

## Podle typu vozidla

| typ_vozidla | pruchodu | prumer_min | median_min | p90_min | podil_nad_3_min |
|---|---|---|---|---|---|
| tramvaj | 508023 | 1 | 0 | 3 | 12.3% |
| trolejbus | 256237 | 1.22 | 1 | 3 | 14.7% |
| regionální autobus | 824330 | 1.7 | 1 | 5 | 23.6% |
| autobus MHD | 604134 | 1.72 | 1 | 4 | 21.8% |
| vlak | 78309 | 1.89 | 1 | 5 | 20.9% |

## Brněnská MHD – průměrné zpoždění podle hodiny (pracovní dny)

Hodiny s méně než 200 průjezdy jsou prázdné.

| hodina | tramvaj | trolejbus | autobus MHD |
|---:|---:|---:|---:|
| 0 |  |  | 1.07 |
| 1 |  |  | 0.86 |
| 2 |  |  | 0.75 |
| 3 |  |  | 0.94 |
| 4 | 0.23 | 0.19 | 1.15 |
| 5 | 0.61 | 0.53 | 1.15 |
| 6 | 0.73 | 0.70 | 0.97 |
| 7 | 1.14 | 1.44 | 1.72 |
| 8 | 1.16 | 1.82 | 2.01 |
| 9 | 0.91 | 0.92 | 1.10 |
| 10 | 0.89 | 0.79 | 1.13 |
| 11 | 0.83 | 0.78 | 1.12 |
| 12 | 0.92 | 0.84 | 1.33 |
| 13 | 1.03 | 1.03 | 1.73 |
| 14 | 1.18 | 1.50 | 2.30 |
| 15 | 1.34 | 2.20 | 3.81 |
| 16 | 1.53 | 2.39 | 4.29 |
| 17 | 1.46 | 1.76 | 2.64 |
| 18 | 1.14 | 1.28 | 1.39 |
| 19 | 0.97 | 1.01 | 1.56 |
| 20 | 0.79 | 0.85 | 1.02 |
| 21 | 0.84 | 1.25 | 1.15 |
| 22 | 0.59 | 0.89 | 1.11 |
| 23 | 0.64 | 0.63 | 1.70 |

## Brněnská MHD – nejvíc zpožděné linky (aspoň 500 průjezdů)

| typ_vozidla | linka | pruchodu | prumer_min | p90_min | podil_nad_3_min |
|---|---|---|---|---|---|
| autobus MHD | E50 | 6906 | 3.91 | 10 | 36.0% |
| autobus MHD | 69 | 19423 | 2.93 | 8 | 35.0% |
| autobus MHD | 84 | 31880 | 2.91 | 8 | 34.7% |
| autobus MHD | 67 | 33923 | 2.74 | 7 | 39.0% |
| autobus MHD | 44 | 32654 | 2.61 | 7 | 35.5% |
| autobus MHD | 49 | 27062 | 2.45 | 6 | 34.2% |
| autobus MHD | 47 | 4188 | 2.09 | 5 | 31.5% |
| autobus MHD | N95 | 6214 | 2.04 | 5 | 31.3% |
| autobus MHD | 77 | 15149 | 2.03 | 5 | 24.9% |
| autobus MHD | 50 | 27880 | 2.02 | 4 | 16.7% |
| autobus MHD | 211 | 1563 | 1.86 | 4 | 13.9% |
| trolejbus | 27 | 13746 | 1.82 | 4 | 21.2% |
| autobus MHD | N98 | 9277 | 1.81 | 4 | 27.2% |
| autobus MHD | 600 | 3532 | 1.77 | 4 | 21.8% |
| autobus MHD | 78 | 38971 | 1.74 | 4 | 24.4% |

## Brněnská MHD – nejpřesnější linky (aspoň 500 průjezdů)

| typ_vozidla | linka | pruchodu | prumer_min | p90_min | podil_nad_3_min |
|---|---|---|---|---|---|
| trolejbus | 35 | 3995 | 0.33 | 1 | 0.7% |
| autobus MHD | 66 | 2454 | 0.35 | 1 | 3.2% |
| tramvaj | 181 | 2516 | 0.45 | 2 | 5.0% |
| autobus MHD | 302 | 635 | 0.46 | 1 | 4.4% |
| trolejbus | 39 | 7295 | 0.46 | 1 | 4.0% |
| trolejbus | 32 | 9252 | 0.51 | 2 | 2.6% |
| autobus MHD | 37 | 1314 | 0.59 | 2 | 4.0% |
| autobus MHD | 54 | 8490 | 0.61 | 2 | 6.6% |
| trolejbus | 38 | 7657 | 0.66 | 2 | 5.5% |
| autobus MHD | 57 | 31348 | 0.66 | 2 | 6.2% |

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
