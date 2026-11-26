# Final change model, persistence rule

| Factor | Estimate | t | Odds ratio [95% CI] | for | 2017-20 est. (t) | 2020-23 est. (t) | alone est. (t) | expected | VIF |
|---|---|---|---|---|---|---|---|---|---|
| Constant (corrected for the sample design) | -5.141 | -22.09 | | | | | | | |
| ***Land at the start*** | | | | | | | | | |
| Tree cover on the cell (vs open land) | 0.146 | 2.90 | 1.16 [1.05, 1.28] | yes vs no | 0.256 (3.9) | 0.028 (0.5) | 0.096 (2.0) | - ✗ | 1.2 |
| Bare-ground probability, year before (Dynamic World) | 1.182 | 2.86 | 1.13 [1.04, 1.22] | +0.1 | 0.929 (1.5) | 1.094 (2.4) | -9.575 (-11.6) | + ⇄ | 1.3 |
| Cropping intensity, year before (NDVI range) | -0.493 | -4.14 | 0.95 [0.93, 0.97] | +0.1 | 0.182 (1.1) | -0.963 (-6.3) | -3.788 (-30.1) | - ↕ | 1.2 |
| Already looks partly built, year before (Dynamic World) - control | 8.541 | 38.97 | 2.35 [2.25, 2.45] | +0.1 | 9.072 (35.3) | 8.044 (36.5) | 10.492 (40.1) | + | 2.1 |
| ***Land use within 1 km (% by area; base: open land)*** | | | | | | | | | |
| Built (residential + non-residential), linear term | 0.102 | 28.80 | 2.77 [2.59, 2.97] | +10 | 0.101 (22.3) | 0.105 (25.6) | 0.135 (45.3) | + | 24.2 |
| Built, squared term (% squared / 100) | -0.108 | -26.97 | 0.34 [0.31, 0.37] | +10 | -0.111 (-22.6) | -0.106 (-24.7) | -0.113 (-32.6) | - | 15.1 |
|   → together: odds vs fully open surroundings x4.99 at 20% built, x11.11 at the peak (47%), x9.31 at 60%, x3.48 at 80% (estimate column: peak, %) | 47.214 | -- | 11.11 | peak vs 0% | 45.318 (--) | 49.318 (--) | -- (--) | + | -- |
| ***Urban form*** | | | | | | | | | |
| Ln(km to the dense city, 1 km window >= 40% built) | 0.159 | 6.74 | 0.90 [0.87, 0.92] | half as far | 0.117 (4.2) | 0.204 (6.9) | -0.726 (-58.6) | - ✗ ⇄ | 5.8 |
| Ln(night lights within 1 km) | 0.508 | 9.93 | 1.42 [1.33, 1.52] | twice as much | 0.563 (10.0) | 0.444 (6.8) | 1.215 (40.6) | + | 7.6 |
| ***Accessibility*** | | | | | | | | | |
| Road length in the 4 km x 4 km window (10 km) | -0.030 | -5.14 | 0.97 [0.96, 0.98] | +1 | -0.032 (-5.0) | -0.028 (-4.1) | 0.126 (26.5) | + ✗ ⇄ | 4.8 |
| ***Villages and settlements*** | | | | | | | | | |
| Polling stations within 1 km, 2017 (settlement density) | -0.011 | -3.40 | 0.95 [0.92, 0.98] | +5 | -0.021 (-5.7) | -0.002 (-0.6) | 0.066 (7.6) | - ⇄ | 2.0 |
| ***Supply constraints*** | | | | | | | | | |
| Slope (degrees) | 0.053 | 6.94 | 1.05 [1.04, 1.07] | +1 | 0.055 (5.2) | 0.050 (5.1) | 0.005 (0.4) | - ✗ | 3.1 |
| Relief within 150 m (m) | -0.109 | -6.81 | 0.58 [0.49, 0.68] | +5 | -0.120 (-5.6) | -0.099 (-6.0) | -0.039 (-3.0) | - | 3.2 |
| Ln(1 + height above the nearest drain, m) | 0.175 | 9.70 | 1.13 [1.10, 1.16] | twice as much | 0.189 (8.7) | 0.161 (7.2) | 0.062 (2.9) | + | 1.2 |
| Ln(km to a lake >= 2 ha) | 0.077 | 3.11 | 0.95 [0.92, 0.98] | half as far | 0.065 (2.1) | 0.088 (3.1) | -0.211 (-6.0) | ? ⇄ | 1.5 |
| Within 100 m of a lake | -0.451 | -6.48 | 0.64 [0.56, 0.73] | yes vs no | -0.443 (-4.8) | -0.441 (-5.2) | -0.493 (-7.9) | - | 1.4 |
| Military, forest, protected or airport land | -0.746 | -4.33 | 0.47 [0.34, 0.66] | yes vs no | -1.318 (-6.5) | -0.317 (-1.7) | 0.015 (0.1) | - ⇄ | 1.1 |
| ***Master plan 2031 zone (base: conservation / agriculture)*** | | | | | | | | | |
| Peri-urban zone | -0.122 | -2.13 | 0.88 [0.79, 0.99] | yes vs no | -0.195 (-2.7) | -0.065 (-1.0) | -0.329 (-3.3) | + ✗ | 1.0 |
| Manufacturing zone | 0.292 | 2.84 | 1.34 [1.09, 1.64] | yes vs no | 0.317 (2.4) | 0.269 (2.2) | 0.513 (3.2) | + | 1.0 |
| Protected green / water / special | -0.370 | -6.74 | 0.69 [0.62, 0.77] | yes vs no | -0.393 (-5.3) | -0.343 (-5.4) | -1.076 (-12.2) | - | 1.1 |
| ***District (base: Rangareddy)*** | | | | | | | | | |
| Medak | 0.099 | 1.73 | 1.10 [0.99, 1.23] | yes vs no | 0.154 (2.2) | 0.052 (0.8) | -- (--) | ? | -- |
| Nalgonda | -0.195 | -3.04 | 0.82 [0.73, 0.93] | yes vs no | -0.234 (-2.9) | -0.143 (-1.9) | -- (--) | ? | -- |
| Mahabubnagar | -0.051 | -0.87 | 0.95 [0.85, 1.07] | yes vs no | 0.004 (0.0) | -0.087 (-1.2) | -- (--) | ? ↕ | -- |
| Hyderabad | -0.550 | -3.81 | 0.58 [0.43, 0.77] | yes vs no | -0.423 (-2.5) | -0.655 (-4.0) | -- (--) | ? | -- |
| ***Period*** | | | | | | | | | |
| 2020-2023 (vs 2017-2020) | -0.021 | -0.76 | 0.98 [0.93, 1.03] | yes vs no | -- (--) | -- (--) | -- (--) | ? | -- |

✗ sign differs from the expectation; ↕ sign differs between the two periods; ⇄ sign differs from the factor on its own (with district and period only), i.e. the other factors reverse it.

| | cells | changes | parameters | rho2 | adj. rho2 | BIC | held-out AUC | held-out log-loss | AUC 2017-20 → 2020-23 |
|---|---|---|---|---|---|---|---|---|---|
| pooled | 120,000 | 54,598 | 25 | 0.465 | 0.464 | 88,821 | 0.9192 | 0.3700 | 0.9118 |
| 2017-20 | 60,000 | 25,564 | 24 | 0.480 | 0.480 | 42,795 | 0.9250 | 0.3558 | -- |
| 2020-23 | 60,000 | 29,034 | 24 | 0.450 | 0.450 | 45,955 | 0.9133 | 0.3823 | -- |
| pooled, current model (06 census) | 120,000 | 54,598 | 24 | -- | -- | 117,339 | 0.8489 | 0.4890 | 0.8413 |
| pooled, final without the Dynamic World 'built' control | 120,000 | 54,598 | 24 | -- | -- | 110,787 | 0.8644 | 0.4616 | -- |
| pooled, final with res %, non-res %, mix and WorldPop back in place of built % | 120,000 | 54,598 | 28 | -- | -- | 90,359 | 0.9171 | 0.3764 | -- |

Removed by the explainability screen (not candidates):

| factor | reason |
|---|---|
| Elevation (100 m) | negative on its own (-0.56, t -5.5), positive in the model (+0.24), not significant in 2017-20; no mechanism we can name once slope, relief and drainage are in |
| Inside GHMC (village values are city-wide averages) | a control for census values being city-wide averages inside GHMC; with the census factors eliminated it has no job left, and its sign flips (+1.54 alone, -0.20 in the model) |

Eliminated jointly: robust Wald χ² = 131.5 on 25 df, p = 0.00

| step | eliminated | t when eliminated |
|---|---|---|
| 1 | SC / ST (% of people) | 0.02 |
| 2 | Trees | 0.10 |
| 3 | Households with a four-wheeler (%) | -0.15 |
| 4 | Water | -0.17 |
| 5 | Public / semi-public zone | -0.26 |
| 6 | GO 111 bio-conservation zone | -0.24 |
| 7 | Literacy rate (% aged 7+) | 0.29 |
| 8 | Agricultural workers (% of workers) | 0.24 |
| 9 | Ln(workers within ~5 km) | -0.49 |
| 10 | Ln(workers per km2 in the village / town) | 0.47 |
| 11 | Software / IT services (% of jobs within ~5 km) | 0.87 |
| 12 | Ln(km to the nearest major road) | -1.02 |
| 13 | Establishments with 100+ workers (% of jobs within ~5 km) | 1.34 |
| 14 | Residential zone | 1.44 |
| 15 | Ln(people per km2 in the village / town) | -1.46 |
| 16 | Ln(minutes to the nearest ORR interchange on the road network) | 1.53 |
| 17 | Commercial / multiple-use zone | 1.38 |
| 18 | Not covered by the 2031 sheets | 1.43 |
| 19 | Ln(minutes to the old CBD on the road network), slope within 35 min | 1.50 |
| 20 | Ln(minutes to the old CBD): change in slope beyond 35 min (left with Ln(minutes to the old CBD on the road network), slope within 35 min) | -6.95 |
| 21 | GO 111 zone (within 10 km of Osman / Himayat Sagar) | -0.40 |
| 22 | Manufacturing (% of jobs within ~5 km) | 0.60 |
| 23 | Households with a two- or three-wheeler (%) | -1.80 |
| 24 | Recent building nearby: % of 1 km changed in the previous period (2020-23 only) | 1.81 |
| 25 | Ln(km to the nearest polling station, 2017: the village core) | -1.73 |
