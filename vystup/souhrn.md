# Souhrn zpoždění – 2026-12-04 až 2026-12-14

Vytvořeno skriptem `zpracuj_data.py` ze 11 dní. Jednotkou je **průjezd vozidla zastávkou** (zpoždění hlášené při odjezdu z poslední zastávky), zpoždění v celých minutách, „zpožděný“ = aspoň 3 min.

## Podle typu vozidla

| typ_vozidla | pruchodu | prumer_min | median_min | p90_min | podil_nad_3_min |
|---|---|---|---|---|---|
| tramvaj | 658757 | 0.97 | 0 | 3 | 11.6% |
| trolejbus | 332442 | 1.15 | 1 | 3 | 13.7% |
| autobus MHD | 800940 | 1.63 | 1 | 4 | 20.7% |
| regionální autobus | 1028516 | 1.64 | 1 | 4 | 22.7% |
| vlak | 103563 | 1.91 | 1 | 5 | 20.6% |

## Brněnská MHD – průměrné zpoždění podle hodiny (pracovní dny)

Hodiny s méně než 200 průjezdy jsou prázdné.

| hodina | tramvaj | trolejbus | autobus MHD |
|---:|---:|---:|---:|
| 0 |  |  | 1.02 |
| 1 |  |  | 0.85 |
| 2 |  |  | 0.72 |
| 3 |  |  | 0.92 |
| 4 | 0.23 | 0.20 | 1.14 |
| 5 | 0.60 | 0.53 | 1.14 |
| 6 | 0.72 | 0.70 | 0.96 |
| 7 | 1.12 | 1.48 | 1.76 |
| 8 | 1.16 | 1.92 | 2.09 |
| 9 | 1.00 | 0.93 | 1.13 |
| 10 | 0.87 | 0.79 | 1.08 |
| 11 | 0.80 | 0.78 | 1.09 |
| 12 | 0.89 | 0.84 | 1.28 |
| 13 | 1.00 | 1.01 | 1.65 |
| 14 | 1.18 | 1.47 | 2.22 |
| 15 | 1.35 | 2.14 | 3.65 |
| 16 | 1.52 | 2.31 | 4.06 |
| 17 | 1.49 | 1.66 | 2.50 |
| 18 | 1.14 | 1.24 | 1.33 |
| 19 | 0.97 | 0.97 | 1.50 |
| 20 | 0.78 | 0.81 | 1.01 |
| 21 | 0.84 | 1.19 | 1.14 |
| 22 | 0.59 | 0.84 | 1.08 |
| 23 | 0.82 | 0.58 | 1.74 |

## Brněnská MHD – nejvíc zpožděné linky (aspoň 500 průjezdů)

| typ_vozidla | linka | pruchodu | prumer_min | p90_min | podil_nad_3_min |
|---|---|---|---|---|---|
| autobus MHD | E50 | 8094 | 3.69 | 9 | 34.6% |
| tramvaj | H4 | 693 | 2.9 | 13 | 20.9% |
| autobus MHD | 84 | 42378 | 2.74 | 8 | 33.2% |
| autobus MHD | 69 | 25532 | 2.61 | 8 | 32.0% |
| autobus MHD | 67 | 46087 | 2.59 | 7 | 37.3% |
| autobus MHD | 49 | 35264 | 2.44 | 6 | 34.8% |
| autobus MHD | 44 | 43335 | 2.38 | 6 | 32.4% |
| autobus MHD | 47 | 4893 | 2.1 | 5 | 31.8% |
| autobus MHD | N95 | 8718 | 1.96 | 4 | 30.3% |
| autobus MHD | 77 | 18772 | 1.95 | 5 | 24.0% |
| autobus MHD | 211 | 1821 | 1.86 | 4 | 13.7% |
| autobus MHD | N93 | 13180 | 1.79 | 4 | 27.2% |
| autobus MHD | N98 | 13134 | 1.79 | 4 | 27.2% |
| autobus MHD | 50 | 37506 | 1.76 | 4 | 15.3% |
| autobus MHD | 40 | 17891 | 1.68 | 4 | 23.0% |

## Brněnská MHD – nejpřesnější linky (aspoň 500 průjezdů)

| typ_vozidla | linka | pruchodu | prumer_min | p90_min | podil_nad_3_min |
|---|---|---|---|---|---|
| trolejbus | 35 | 4561 | 0.33 | 1 | 0.7% |
| autobus MHD | 66 | 2867 | 0.35 | 1 | 3.0% |
| autobus MHD | 302 | 864 | 0.41 | 1 | 3.6% |
| tramvaj | 181 | 2516 | 0.45 | 2 | 5.0% |
| trolejbus | 39 | 9521 | 0.47 | 1 | 4.0% |
| trolejbus | 32 | 11880 | 0.49 | 1 | 2.3% |
| autobus MHD | 36 | 574 | 0.55 | 2 | 3.8% |
| autobus MHD | 37 | 1612 | 0.57 | 2 | 3.4% |
| autobus MHD | 54 | 11201 | 0.58 | 2 | 6.2% |
| tramvaj | 7 | 30199 | 0.65 | 2 | 6.7% |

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
