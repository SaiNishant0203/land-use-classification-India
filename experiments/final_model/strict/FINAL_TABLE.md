# Final change model, strict rule

| Factor | Estimate | t | Odds ratio [95% CI] | for | 2017-20 est. (t) | 2020-23 est. (t) | alone est. (t) | expected | VIF |
|---|---|---|---|---|---|---|---|---|---|
| Constant (corrected for the sample design) | -6.723 | -12.24 | | | | | | | |
| ***Land at the start*** | | | | | | | | | |
| Tree cover on the cell (vs open land) | -0.916 | -13.86 | 0.40 [0.35, 0.46] | yes vs no | -0.825 (-8.9) | -1.020 (-11.7) | -1.143 (-16.4) | - | 1.4 |
| Bare-ground probability, year before (Dynamic World) | 2.716 | 5.36 | 1.31 [1.19, 1.45] | +0.1 | 3.265 (4.2) | 2.050 (3.6) | 0.708 (1.1) | + | 1.3 |
| Cropping intensity, year before (NDVI range) | -1.301 | -8.54 | 0.88 [0.85, 0.90] | +0.1 | -0.882 (-3.9) | -1.637 (-8.4) | -4.448 (-28.7) | - | 1.2 |
| Already looks partly built, year before (Dynamic World) - control | 3.848 | 29.41 | 1.47 [1.43, 1.51] | +0.1 | 4.261 (26.3) | 3.464 (22.2) | 5.966 (42.7) | + | 1.9 |
| ***Land use within 1 km (% by area; base: open land)*** | | | | | | | | | |
| Built (residential + non-residential), linear term | 0.034 | 8.62 | 1.41 [1.30, 1.52] | +10 | 0.043 (8.6) | 0.025 (5.4) | 0.096 (32.2) | + | 17.1 |
| Built, squared term (% squared / 100) | -0.044 | -11.61 | 0.64 [0.60, 0.69] | +10 | -0.053 (-10.7) | -0.035 (-7.9) | -0.078 (-21.9) | - | 12.1 |
|   → together: odds vs fully open surroundings x1.65 at 20% built, x1.92 at the peak (38%), x1.56 at 60%, x0.89 at 80% (estimate column: peak, %) | 38.318 | -- | 1.92 | peak vs 0% | 40.106 (--) | 35.874 (--) | -- (--) | + | -- |
| Trees | -0.010 | -3.80 | 0.90 [0.85, 0.95] | +10 | -0.009 (-2.5) | -0.012 (-3.5) | -0.035 (-10.4) | - | 1.7 |
| ***Momentum*** | | | | | | | | | |
| Recent building nearby: % of 1 km changed in the previous period (2020-23 only) | 0.115 | 4.59 | 1.78 [1.39, 2.27] | +5 | -- (--) | 0.155 (5.6) | 0.630 (11.8) | + | 1.1 |
| ***Urban form*** | | | | | | | | | |
| Ln(night lights within 1 km) | 0.495 | 7.60 | 1.41 [1.29, 1.54] | twice as much | 0.516 (6.9) | 0.431 (5.1) | 1.047 (31.8) | + | 7.2 |
| ***Accessibility*** | | | | | | | | | |
| Ln(minutes to the old CBD on the road network), slope within 35 min | 0.803 | 4.77 | 0.57 [0.46, 0.72] | half as far | 1.085 (4.8) | 0.473 (2.5) | -0.535 (-3.0) | ? ⇄ | 20.4 |
| Ln(minutes to the old CBD): change in slope beyond 35 min | -2.423 | -10.08 | 5.36 [3.87, 7.44] | half as far | -2.785 (-8.8) | -2.041 (-7.5) | -3.480 (-11.9) | - | 15.6 |
|   → total slope beyond the knot (sum of the two rows above) | -1.620 | -8.71 | 3.07 [2.39, 3.96] | half as far | -1.700 (--) | -1.568 (--) | -- (--) | - | -- |
| Ln(km to the nearest major road) | -0.089 | -3.16 | 1.06 [1.02, 1.10] | half as far | -0.066 (-1.9) | -0.123 (-3.6) | -0.569 (-19.7) | - | 1.3 |
| ***Villages and settlements*** | | | | | | | | | |
| Polling stations within 1 km, 2017 (settlement density) | -0.012 | -3.61 | 0.94 [0.91, 0.97] | +5 | -0.014 (-3.3) | -0.010 (-2.4) | 0.034 (7.2) | - ⇄ | 2.5 |
| Ln(km to the nearest polling station, 2017: the village core) | 0.285 | 6.04 | 0.82 [0.77, 0.87] | half as far | 0.378 (6.7) | 0.200 (3.3) | -0.492 (-10.1) | ? ⇄ | 1.7 |
| ***Supply constraints*** | | | | | | | | | |
| Slope (degrees) | -0.072 | -7.01 | 0.93 [0.91, 0.95] | +1 | -0.066 (-4.9) | -0.077 (-5.3) | -0.083 (-6.2) | - | 3.6 |
| Relief within 150 m (m) | -0.107 | -5.83 | 0.59 [0.49, 0.70] | +5 | -0.126 (-5.1) | -0.090 (-3.6) | -0.097 (-5.3) | - | 3.9 |
| Ln(1 + height above the nearest drain, m) | 0.057 | 2.64 | 1.04 [1.01, 1.07] | twice as much | 0.025 (0.9) | 0.090 (3.3) | -0.044 (-1.8) | + ⇄ | 1.3 |
| Ln(km to a lake >= 2 ha) | 0.072 | 1.97 | 0.95 [0.91, 1.00] | half as far | 0.032 (0.6) | 0.101 (2.4) | -0.193 (-4.8) | ? ⇄ | 1.6 |
| Within 100 m of a lake | -0.781 | -7.59 | 0.46 [0.37, 0.56] | yes vs no | -0.966 (-6.8) | -0.606 (-4.7) | -0.883 (-8.4) | - | 1.5 |
| Military, forest, protected or airport land | -1.341 | -4.71 | 0.26 [0.15, 0.46] | yes vs no | -1.569 (-5.5) | -1.092 (-3.0) | -0.893 (-3.8) | - | 1.1 |
| ***Jobs, Economic Census 2013*** | | | | | | | | | |
| Manufacturing (% of jobs within ~5 km) | -0.009 | -3.52 | 0.92 [0.87, 0.96] | +10 | -0.011 (-3.6) | -0.006 (-2.1) | 0.021 (6.4) | ? ⇄ | 1.6 |
| Establishments with 100+ workers (% of jobs within ~5 km) | 0.006 | 2.41 | 1.07 [1.01, 1.12] | +10 | 0.007 (2.5) | 0.006 (1.8) | 0.037 (11.2) | + | 1.9 |
| ***Master plan 2031 zone (base: conservation / agriculture)*** | | | | | | | | | |
| Manufacturing zone | 0.686 | 6.21 | 1.99 [1.60, 2.47] | yes vs no | 0.701 (5.0) | 0.682 (4.2) | 0.492 (2.7) | + | 1.0 |
| Protected green / water / special | -0.640 | -7.53 | 0.53 [0.45, 0.62] | yes vs no | -0.638 (-5.0) | -0.629 (-6.0) | -1.598 (-14.4) | - | 1.2 |
| ***District (base: Rangareddy)*** | | | | | | | | | |
| Medak | 0.481 | 4.45 | 1.62 [1.31, 2.00] | yes vs no | 0.584 (3.6) | 0.384 (3.2) | -- (--) | ? | -- |
| Nalgonda | -0.230 | -1.72 | 0.79 [0.61, 1.03] | yes vs no | -0.149 (-1.0) | -0.289 (-1.6) | -- (--) | ? | -- |
| Mahabubnagar | 0.224 | 1.47 | 1.25 [0.93, 1.68] | yes vs no | 0.475 (2.3) | -0.026 (-0.2) | -- (--) | ? ↕ | -- |
| Hyderabad | -0.106 | -0.68 | 0.90 [0.66, 1.22] | yes vs no | 0.121 (0.7) | -0.378 (-2.0) | -- (--) | ? ↕ | -- |
| ***Period*** | | | | | | | | | |
| 2020-2023 (vs 2017-2020) | -0.259 | -6.32 | 0.77 [0.71, 0.84] | yes vs no | -- (--) | -- (--) | -- (--) | ? | -- |

✗ sign differs from the expectation; ↕ sign differs between the two periods; ⇄ sign differs from the factor on its own (with district and period only), i.e. the other factors reverse it.

| | cells | changes | parameters | rho2 | adj. rho2 | BIC | held-out AUC | held-out log-loss | AUC 2017-20 → 2020-23 |
|---|---|---|---|---|---|---|---|---|---|
| pooled | 120,000 | 12,314 | 30 | 0.297 | 0.296 | 56,186 | 0.8759 | 0.2344 | 0.8700 |
| 2017-20 | 60,000 | 6,034 | 28 | 0.312 | 0.311 | 27,237 | 0.8822 | 0.2262 | -- |
| 2020-23 | 60,000 | 6,280 | 29 | 0.285 | 0.284 | 29,061 | 0.8717 | 0.2411 | -- |
| pooled, current model (06 census) | 120,000 | 12,314 | 25 | -- | -- | 60,944 | 0.8407 | 0.2545 | 0.8361 |
| pooled, final without the Dynamic World 'built' control | 120,000 | 12,314 | 29 | -- | -- | 58,698 | 0.8589 | 0.2448 | -- |
| pooled, final with res %, non-res %, mix and WorldPop back in place of built % | 120,000 | 12,314 | 33 | -- | -- | 55,910 | 0.8769 | 0.2331 | -- |

Removed by the explainability screen (not candidates):

| factor | reason |
|---|---|
| Elevation (100 m) | negative on its own (-0.56, t -5.5), positive in the model (+0.24), not significant in 2017-20; no mechanism we can name once slope, relief and drainage are in |
| Inside GHMC (village values are city-wide averages) | a control for census values being city-wide averages inside GHMC; with the census factors eliminated it has no job left, and its sign flips (+1.54 alone, -0.20 in the model) |
| Road length in the 4 km x 4 km window (10 km) | auto: weak (t -2.74) and its sign (-0.019) is against both the expected sign (+) and its sign on its own (+0.114) |
| Ln(people per km2 in the village / town) | auto: weak (t -2.21) and its sign (-0.044) is against both the expected sign (+) and its sign on its own (+0.473) |

Eliminated jointly: robust Wald χ² = 29.0 on 18 df, p = 0.05

| step | eliminated | t when eliminated |
|---|---|---|
| 1 | Ln(workers within ~5 km) | 0.06 |
| 2 | Literacy rate (% aged 7+) | 0.12 |
| 3 | Ln(minutes to the nearest ORR interchange on the road network) | 0.33 |
| 4 | Ln(workers per km2 in the village / town) | -0.34 |
| 5 | GO 111 bio-conservation zone | 0.47 |
| 6 | Water | -0.57 |
| 7 | Commercial / multiple-use zone | 0.61 |
| 8 | Ln(km to the dense city, 1 km window >= 40% built) | -0.67 |
| 9 | Peri-urban zone | -0.84 |
| 10 | Software / IT services (% of jobs within ~5 km) | -0.92 |
| 11 | Households with a four-wheeler (%) | 0.86 |
| 12 | Households with a two- or three-wheeler (%) | -1.05 |
| 13 | Public / semi-public zone | 1.06 |
| 14 | Not covered by the 2031 sheets | 1.48 |
| 15 | Agricultural workers (% of workers) | 1.36 |
| 16 | GO 111 zone (within 10 km of Osman / Himayat Sagar) | 1.83 |
| 17 | SC / ST (% of people) | -1.83 |
| 18 | Residential zone | 1.76 |
