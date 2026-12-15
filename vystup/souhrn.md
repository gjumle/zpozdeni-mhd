# Souhrn zpoždění – 2026-12-04 až 2026-12-13

Vytvořeno skriptem `zpracuj_data.py` ze 10 dní. Jednotkou je **průjezd vozidla zastávkou** (zpoždění hlášené při odjezdu z poslední zastávky), zpoždění v celých minutách, „zpožděný“ = aspoň 3 min.

## Podle typu vozidla

| typ_vozidla | pruchodu | prumer_min | median_min | p90_min | podil_nad_3_min |
|---|---|---|---|---|---|
| tramvaj | 587803 | 0.96 | 0 | 3 | 11.4% |
| trolejbus | 297384 | 1.15 | 1 | 3 | 13.6% |
| autobus MHD | 719252 | 1.64 | 1 | 4 | 20.9% |
| regionální autobus | 904908 | 1.66 | 1 | 4 | 22.9% |
| vlak | 93318 | 1.86 | 0 | 5 | 20.2% |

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
| autobus MHD | E50 | 6958 | 3.89 | 10 | 35.8% |
| tramvaj | H4 | 637 | 2.91 | 13 | 20.7% |
| autobus MHD | 84 | 38071 | 2.79 | 8 | 33.3% |
| autobus MHD | 69 | 22888 | 2.63 | 8 | 31.7% |
| autobus MHD | 67 | 41667 | 2.59 | 7 | 37.1% |
| autobus MHD | 49 | 31451 | 2.48 | 6 | 35.1% |
| autobus MHD | 44 | 39026 | 2.38 | 6 | 32.5% |
| autobus MHD | 47 | 4188 | 2.09 | 5 | 31.5% |
| autobus MHD | N95 | 8039 | 1.98 | 5 | 30.9% |
| autobus MHD | 77 | 16471 | 1.96 | 5 | 24.0% |
| autobus MHD | 211 | 1563 | 1.86 | 4 | 13.9% |
| autobus MHD | N98 | 12076 | 1.84 | 4 | 28.1% |
| autobus MHD | N93 | 12148 | 1.83 | 4 | 28.0% |
| autobus MHD | 50 | 33842 | 1.81 | 4 | 15.2% |
| autobus MHD | 600 | 3967 | 1.69 | 4 | 20.7% |

## Brněnská MHD – nejpřesnější linky (aspoň 500 průjezdů)

| typ_vozidla | linka | pruchodu | prumer_min | p90_min | podil_nad_3_min |
|---|---|---|---|---|---|
| trolejbus | 35 | 3995 | 0.33 | 1 | 0.7% |
| autobus MHD | 66 | 2454 | 0.35 | 1 | 3.2% |
| autobus MHD | 302 | 783 | 0.42 | 1 | 3.7% |
| tramvaj | 181 | 2516 | 0.45 | 2 | 5.0% |
| trolejbus | 39 | 8672 | 0.48 | 1 | 4.1% |
| trolejbus | 32 | 10580 | 0.49 | 1 | 2.4% |
| autobus MHD | 36 | 574 | 0.55 | 2 | 3.8% |
| autobus MHD | 54 | 10047 | 0.57 | 2 | 6.1% |
| autobus MHD | 37 | 1564 | 0.58 | 2 | 3.5% |
| tramvaj | 7 | 26695 | 0.62 | 2 | 6.4% |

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
