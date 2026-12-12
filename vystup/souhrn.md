# Souhrn zpoždění – 2026-12-04 až 2026-12-10

Vygenerováno 12. 12. 2026 18:52 skriptem `zpracuj_data.py`. Jednotkou je **průjezd vozidla zastávkou** (zpoždění hlášené při odjezdu z poslední zastávky), zpoždění v celých minutách, „zpožděný“ = aspoň 3 min.

## Podle typu vozidla

| typ_vozidla | pruchodu | prumer_min | median_min | p90_min | podil_nad_3_min |
|---|---|---|---|---|---|
| tramvaj | 437086 | 1 | 0 | 3 | 12.4% |
| trolejbus | 220768 | 1.22 | 1 | 3 | 14.8% |
| regionální autobus | 700290 | 1.72 | 1 | 5 | 23.8% |
| autobus MHD | 522299 | 1.73 | 1 | 4 | 21.8% |
| vlak | 67532 | 1.95 | 1 | 5 | 21.5% |

## Brněnská MHD – průměrné zpoždění podle hodiny (pracovní dny)

Hodiny s méně než 200 průjezdy jsou prázdné.

| hodina | tramvaj | trolejbus | autobus MHD |
|---:|---:|---:|---:|
| 0 |  |  | 0.97 |
| 1 |  |  | 0.79 |
| 2 |  |  | 0.70 |
| 3 |  |  | 0.89 |
| 4 | 0.25 | 0.20 | 1.16 |
| 5 | 0.63 | 0.55 | 1.17 |
| 6 | 0.74 | 0.71 | 1.00 |
| 7 | 1.18 | 1.47 | 1.77 |
| 8 | 1.20 | 1.92 | 2.10 |
| 9 | 0.96 | 0.97 | 1.15 |
| 10 | 0.90 | 0.80 | 1.14 |
| 11 | 0.83 | 0.78 | 1.11 |
| 12 | 0.91 | 0.85 | 1.23 |
| 13 | 0.99 | 0.93 | 1.46 |
| 14 | 1.15 | 1.34 | 2.14 |
| 15 | 1.39 | 2.13 | 3.75 |
| 16 | 1.61 | 2.60 | 4.69 |
| 17 | 1.47 | 1.87 | 2.89 |
| 18 | 1.15 | 1.33 | 1.48 |
| 19 | 0.95 | 0.99 | 1.57 |
| 20 | 0.78 | 0.86 | 1.04 |
| 21 | 0.86 | 1.29 | 1.16 |
| 22 | 0.57 | 0.87 | 1.11 |
| 23 | 0.65 | 0.62 | 1.60 |

## Brněnská MHD – nejvíc zpožděné linky (aspoň 500 průjezdů)

| typ_vozidla | linka | pruchodu | prumer_min | p90_min | podil_nad_3_min |
|---|---|---|---|---|---|
| autobus MHD | E50 | 5758 | 4.04 | 10 | 36.4% |
| autobus MHD | 84 | 27595 | 2.87 | 8 | 34.2% |
| autobus MHD | 69 | 16778 | 2.84 | 8 | 34.7% |
| autobus MHD | 67 | 29493 | 2.73 | 7 | 38.7% |
| autobus MHD | 44 | 28330 | 2.61 | 7 | 35.1% |
| autobus MHD | 49 | 23254 | 2.52 | 6 | 34.3% |
| autobus MHD | N95 | 5524 | 2.1 | 5 | 32.5% |
| autobus MHD | 50 | 24208 | 2.08 | 4 | 16.1% |
| autobus MHD | 47 | 3488 | 2.01 | 5 | 29.8% |
| autobus MHD | 77 | 12841 | 2 | 5 | 25.6% |
| autobus MHD | 211 | 1298 | 1.91 | 4 | 14.6% |
| autobus MHD | N98 | 8209 | 1.81 | 4 | 27.3% |
| autobus MHD | 600 | 2990 | 1.81 | 4 | 22.1% |
| autobus MHD | 40 | 12075 | 1.75 | 4 | 25.1% |
| autobus MHD | N93 | 8224 | 1.71 | 4 | 26.0% |

## Brněnská MHD – nejpřesnější linky (aspoň 500 průjezdů)

| typ_vozidla | linka | pruchodu | prumer_min | p90_min | podil_nad_3_min |
|---|---|---|---|---|---|
| trolejbus | 35 | 3331 | 0.33 | 1 | 0.7% |
| autobus MHD | 66 | 2045 | 0.37 | 1 | 3.6% |
| tramvaj | 181 | 2516 | 0.45 | 2 | 5.0% |
| trolejbus | 39 | 6316 | 0.47 | 1 | 4.0% |
| autobus MHD | 302 | 556 | 0.5 | 1 | 5.0% |
| trolejbus | 32 | 7959 | 0.53 | 2 | 2.9% |
| autobus MHD | 37 | 1252 | 0.58 | 2 | 3.4% |
| autobus MHD | 54 | 7320 | 0.61 | 2 | 6.4% |
| trolejbus | 38 | 6664 | 0.66 | 2 | 5.5% |
| tramvaj | 7 | 20365 | 0.67 | 2 | 7.1% |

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
