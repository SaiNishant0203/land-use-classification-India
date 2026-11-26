# The final change model and its factors (19 November 2026)

*Binary logit of open 20 m land being built on within 3 years, all of HMDA, 2017-20 and 2020-23, 120,000
sampled cells per change rule. Builds on Ethan's new factors (branch `exp/change-model-new-factors`,
`experiments/feature_tests/`) and the 18 Nov refinement (`MODEL_REFINEMENT.md`). The factor-by-factor review
for the meeting is in [`FACTOR_REVIEW.md`](FACTOR_REVIEW.md). Results log #61-#62.*

---

## 1. In one screen

1. **Prof. Eluru's question: do the distance factors spoil each other?** Partly, yes. We tested all 127
   combinations of the seven distances, under both change rules.
   - Four distances keep their sign and stay significant in every combination: dense city, old CBD, ORR and
     major road.
   - Airport, HITEC City and metro are a coin flip. Their sign depends on which other distances are in the
     model. Metro is nearly a copy of CBD distance (r = 0.88). Adding the CBD alone moves metro's
     coefficient by +375%, past zero.
   - The same problem sits outside the distances. Night lights and WorldPop correlate at r = 0.91, and
     residential %, non-residential % and land-use mix all reverse each other's signs.
   - Prediction barely suffered from putting everything in at once (held-out log-loss 0.2517 vs 0.2516).
     The **reading** of individual coefficients did, and in a logit a wrong coefficient multiplies the odds.
2. **What we did about it:**
   - **Distances:** network travel time replaces straight-line distance to the CBD and ORR. Airport, HITEC
     and metro are left out.
   - **WorldPop** is left out.
   - **Land use within 1 km:** one built share and its square replace residential %, non-residential % and
     mix.
   - **Explainability screen:** any weak factor whose sign is against both theory and its own raw
     association is removed.
3. **The final model (strict rule)** has 24 factors plus district and period:

   | | current model (06, 11 Nov) | **final model** |
   |---|---|---|
   | held-out AUC (5 folds of 4 km tiles) | 0.841 | **0.876** |
   | held-out log-loss | 0.2545 | **0.2344** |
   | fit on 2017-20, score on 2020-23 (AUC) | 0.836 | **0.870** |
   | BIC | 60,944 | **56,186** |

   Every factor keeps its sign in both periods (the district dummies aside).
4. **What drives development, in plain words:**
   - **Edge of the city.** Development peaks where about 38% of the 1 km surroundings is already built: odds
     × 1.9 against fully open surroundings.
   - **Beyond about 35 minutes from the old CBD,** half the travel time means × 3.1 the odds.
   - **Brighter night lights:** × 1.4 for twice the brightness.
   - **Recent building nearby:** × 1.8 for 5 more points of the 1 km window built in the previous period.
   - **Barren land converts; farmed land doesn't.**
   - **Away from the village core, not in it** (layouts on fresh land).
   - **Manufacturing zones:** × 2.0.
   - **Held back by:** tree cover (× 0.40), lake buffers (× 0.46), restricted land (× 0.26), protected zones
     (× 0.53), and slope and rocky relief.
5. **ORR: honest caveat.** Network time to an ORR interchange correlates at 0.85 with "beyond 35 min from the
   CBD", because the ORR runs along that ring. With the ring in the model, ORR adds nothing (t 0.6), so we
   can't claim a separate ORR effect.
6. **The change rule.**
   - The same 24 factors on the persistence outcome agree in sign for 25 of 29 terms.
   - The four that disagree are tree cover, slope, village-core distance and large firms (not significant).
     They are the "odd signs" Ethan traced to map-only changes.
   - Under persistence, the "already looks partly built a year before" control is enormous (t 39, against
     t 29 under strict).
   - Both point the same way: the strict rule is the defensible main model. The eyeball check is still the
     proper test.

![The final model's odds ratios](strict/fig_odds.png)

*Each factor's effect on the odds of open land being built on within 3 years, for the change shown in
brackets, with 95% intervals (cluster-robust by 4 km tile). Strict rule, pooled 2017-23.*

---

## 2. Are the distance factors spoiling each other?

### 2.1 Why correlated factors matter more in a logit

In a logit the probability of development is P = 1 / (1 + e^(−V)), with V = b0 + b1·x1 + b2·x2 + …. Each
factor **multiplies** the odds P / (1 − P) by e^(b·Δx). So a coefficient that is off is not a small error
added to the prediction. It multiplies it: a distance coefficient off by 0.5 on the ln-km scale changes the
odds by 2^0.5 = 1.41 for every halving of the distance.

When two factors move together, say CBD distance and metro distance (r = 0.88), the data pin down their
**combined** effect well, but not how to split it between them. The fit can give one too much and the
other too little or the wrong sign, and the two nearly cancel on the cells we have. Three things follow:

1. each one's standard error is inflated by √VIF (VIF = 1 / (1 − R²) of that factor on the others);
2. a coefficient can flip sign, and then the table says something false about that factor;
3. predictions stay fine where the two move together. They go wrong exponentially where the two disagree:
   a place near a metro station but far from the CBD, or a scenario that adds a new metro line. There the
   inflated pair no longer cancels.

With 120,000 cells the standard errors are small, so (1) is not our problem. (2) and (3) are. That is what we
tested.

### 2.2 How strongly they move together

![Correlation of the distance factors](distances/fig_corr.png)

- **Near-duplicates (r ≥ 0.85):**
  - every straight-line distance and its network travel time (0.92-0.95), so a model uses one or the
    other, never both;
  - CBD and metro (0.88);
  - night lights and dense-city distance (−0.85).
- **Strong (0.6-0.75):** CBD with dense city, ORR, HITEC and airport; HITEC with ORR and metro.
- **Fairly independent:** major road, lake, village core (|r| ≤ 0.47 with everything else).

VIF of each distance, among the seven distances and in the full model (strict sample):

| distance | VIF among the distances | VIF in the full model |
|---|---|---|
| Old CBD | 9.9 | 10.8 |
| Metro station | 7.9 | 8.1 |
| HITEC / FD | 2.8 | 3.1 |
| Airport | 2.6 | 2.8 |
| Dense city | 2.3 | 5.4 |
| ORR interchange | 2.3 | 2.8 |
| Major road | 1.3 | 1.4 |

The usual warning line is a VIF of 5 to 10. CBD and metro are at it.

### 2.3 Each distance alone vs all seven together

Same non-distance controls throughout (land at the start, land use within 1 km, night lights, WorldPop,
terrain, lakes, restricted land, large-firm share, district, period).

![Alone vs together](distances/fig_alone_vs_together.png)

| distance (strict) | half as far, alone | half as far, all seven together | sign flips? |
|---|---|---|---|
| Dense city | × 1.17 | × 1.14 | no |
| Old CBD | × 1.36 | × 1.49 | no |
| ORR interchange | × 1.15 | × 1.10 | no |
| Major road | × 1.11 | × 1.10 | no |
| Airport | × 1.09 | × 0.94 | **yes** |
| HITEC / FD | × 1.04 | × 0.98 | **yes** |
| Metro station | × 1.02 | × 0.94 | **yes** |

### 2.4 Every combination: which distances hold up?

We fitted all 127 subsets of the seven distances, and again with network times in place of the CBD, ORR and
HITEC distances. Each dot below is one subset that contains that distance.

![Stability across all subsets](distances/fig_subsets.png)

Strict rule, straight-line distances (64 subsets per factor):

| distance | coefficient range | negative (closer = more) | significant |
|---|---|---|---|
| Dense city | −0.229 to −0.194 | 100% | 100% |
| Old CBD | −0.647 to −0.310 | 100% | 100% |
| ORR interchange | −0.220 to −0.120 | 100% | 100% |
| Major road | −0.166 to −0.125 | 100% | 100% |
| Airport | −0.124 to +0.101 | 56% | 2% |
| HITEC / FD | −0.075 to +0.098 | 50% | 0% |
| Metro station | −0.082 to +0.128 | 48% | 0% |

- **Best subset by BIC:** dense city + CBD + ORR + major road, with both the straight-line and the
  network versions. The network version fits better (BIC 60,310 vs 60,329).
- **Held-out:** the best four and all seven predict the same (log-loss 0.2516 vs 0.2517). Putting them all
  in did not hurt prediction; it hurt interpretation.

### 2.5 Who affects whom

![Pairwise effects](distances/fig_pairwise.png)

Read along a row: how much that factor's coefficient moves when the column factor is added.

- **The four core distances barely move** (mostly within ±15%).
- **The three weak ones are pushed around by CBD and ORR:**
  - metro +375% when the CBD is added, which is past zero;
  - HITEC +209% with the ORR;
  - airport +84% with the CBD.

### 2.6 The same problem in the "near existing development" group

Distances are not the only correlated group. Night lights, WorldPop, the built share within 1 km and
distance to the dense city all measure "how urban is it here" (r 0.81-0.91 with each other).

![Urban intensity group](distances/fig_urban.png)

- **WorldPop** is positive alone and negative once night lights are in (strict: +0.10 → −0.34). WorldPop's
  population model uses night lights among its inputs, which is why the two correlate at 0.91. We keep night
  lights (the stronger, sensibly signed one) and leave WorldPop out. Cost: BIC +37, held-out AUC −0.0002.
  Night-light VIF drops from 10.2 to 7.7.
- **Residential %, non-residential % and land-use mix** are computed from the same 1 km shares. In the
  model, residential and non-residential % turn negative (−0.018 and −0.016, against +0.047 and +0.049
  alone), while mix carries a large positive slope. No single coefficient is readable.
  - We replace the three with **one built share and its square.** That gives a clean inverted U: odds
    × 1.65 at 20% built, a peak of × 1.92 at 38%, × 1.56 at 60% and × 0.89 at 80%, against fully open
    surroundings.
  - Cost: BIC +276 and held-out AUC −0.001 against the best-fitting version (§3.3). We think that is worth
    paying.

### 2.7 What this means for the final model

| rule we applied | why |
|---|---|
| Network travel time replaces straight-line CBD and ORR distance | r 0.92-0.95 with each other; network fits better (Ethan's swap) |
| Airport, HITEC and metro distance are not candidates | sign is a coin flip across the subsets; what they carry can't be told apart from the CBD and ORR |
| WorldPop is not a candidate | near-copy of night lights (r 0.91); its sign flips |
| Built share + its square replace residential %, non-residential % and mix | the three are built from the same shares and reverse each other |
| Explainability screen, then selection again | removes a weak factor whose sign is against both theory and its own raw association (§3.2) |
| Every final factor reported with its VIF, both-period signs and its sign alone | so anyone can see where a coefficient leans on its partners |

---

## 3. The final model

### 3.1 How it was built

- **Outcome (strict rule):** an open 20 m cell at t0 that our map calls built at t0 + 3 **and** where Open
  Buildings shows a building gain. Two periods: 2017-20 and 2020-23. 60,000 cells per period, choice-based
  sample with weights. The constant is corrected as in King and Zeng (2001).
- **Candidates:** 49 factors in 12 groups, every one measured at or before the start of its period.
  - satellite factors from the year before (2016 / 2019);
  - roads as mapped at the start (dated OSM snapshots);
  - polling stations as of 2017;
  - Census 2011 and Economic Census 2013.
- **Selection:** backward elimination at |t| ≥ 1.96 (cluster-robust by 4 km tile), as in Florida's
  Table 18. District and period are always kept. A hinge or a squared term leaves with its parent.
- **Satellite factors at every sampled cell:** bare ground, cropping intensity, height above drainage and
  the Dynamic World "built" control, extracted for all 238,400 cells. Ethan had them for a ~17,600-cell
  subsample only. Script: `build_ee_full.py`.
- **CBD hinge at 35 min:** the lowest BIC of knots from 25 to 50 min, under both rules (35 min ≈ 23 km).

### 3.2 The explainability screen

Four factors passed the statistical selection but have signs we can't explain. They are not in the final
model:

| factor | why it is out |
|---|---|
| Elevation | negative alone (−0.56), positive in the model (+0.24), not significant in 2017-20; no mechanism once slope, relief and drainage are in |
| Inside GHMC | a control for census values being city-wide averages; with the census factors eliminated it has no job left, and its sign flips (+1.54 alone, −0.20 in the model) |
| Road length in the 4 km window | weak (t −2.7); negative in the model against expected + and +0.11 alone |
| People per km² in the village / town | weak (t −2.2); negative in the model against expected + and +0.47 alone |

The last two were removed automatically: a factor with |t| < 3.42 (the BIC threshold at n = 120,000) whose
sign is against both its expected sign and its sign alone is treated as a collinearity artefact. Factors with
no clear expected sign are never removed automatically; they go to the review. Putting all four back would
lower BIC by 33 and raise held-out AUC by 0.0003 (0.8762 vs 0.8759): almost nothing is lost.

### 3.3 Fit

| model (strict rule, same 120,000 cells) | parameters | BIC | held-out AUC | held-out log-loss | AUC 2017-20 → 2020-23 |
|---|---|---|---|---|---|
| current model (06_table18.py census, 11 Nov) | 25 | 60,944 | 0.8407 | 0.2545 | 0.8361 |
| **final model** | 30 | **56,186** | **0.8759** | **0.2344** | **0.8700** |
| final without the Dynamic World "built" control | 29 | 58,698 | 0.8589 | 0.2448 | - |
| final with res %, non-res %, mix and WorldPop back in | 33 | 55,910 | 0.8769 | 0.2331 | - |

- Per period: AUC 0.882 (2017-20) and 0.872 (2020-23); ρ² 0.297 pooled.
- **The Dynamic World control** ("already looks partly built a year before") is the largest single
  addition: AUC +0.017. It is a control, not a driver. It catches cells where construction had already
  started, or where our start map missed buildings. Without it the model still beats the current one
  (0.859 vs 0.841), and no other factor changes sign.
- The eliminated factors are jointly unimportant: robust Wald χ² 29.0 on 18 df, p = 0.05.

### 3.4 The table

The full Table 18 layout, with per-period estimates, the sign of each factor alone, expected signs and VIFs:
[`strict/FINAL_TABLE.md`](strict/FINAL_TABLE.md). Numbers: `strict/final_table.csv`. The factor-by-factor
reading is in [`FACTOR_REVIEW.md`](FACTOR_REVIEW.md).

### 3.5 Where the model expects development

![Model vs observed](strict/fig_map.png)

*Predicted and observed share of open land built on in 3 years, at population scale (sampling weights),
averaged over ~3 km hexagons. The hexagon rates correlate at r = 0.85 (log scale, in-sample).*

---

## 4. The persistence rule

Two checks.

**(a) The final strict specification on the persistence outcome** (`04_rule_check.py`, `rule_check.csv`):

- 25 of 29 signs agree; held-out AUC 0.919.
- The four that differ:

  | factor | strict | persistence |
  |---|---|---|
  | tree cover on the cell | −0.92 | +0.16 |
  | slope | −0.072 | +0.055 |
  | village-core distance | +0.29 | −0.17 |
  | large-firm share | +0.006 | 0.000 (ns) |

- These are the "odd signs" of the persistence run (log #54, #60): steeper land and wooded cells built more,
  and change near village cores. Ethan traced them to changes that Open Buildings doesn't see.

**(b) Persistence with its own selection** (`persist/FINAL_TABLE.md`):

- 19 factors; held-out AUC 0.919.
- The CBD drops out, and the "farther from the dense city → more" sign is back (+0.16).
- The Dynamic World "built" control reaches t 39, and without it AUC falls to 0.864.
- Much of what the persistence rule calls change is land that already looked built before the period.

Both checks point the same way as Ethan's: **the strict rule is the defensible main model.** The eyeball
check (`EYEBALL_CHECK_HOWTO.md`) remains the proper test, and the strict rate (0.23% per 3 years) still
looks low.

---

## 5. What changed from the current model and from Ethan's list

| | current model (11 Nov) | Ethan's proposal (18 Nov) | final |
|---|---|---|---|
| CBD | straight line, one slope | network time | **network time, hinge at 35 min** |
| ORR | straight line, × 1.18 per half | network time | **out:** can't be separated from the 35-min ring (r 0.85) |
| Airport, HITEC, metro | eliminated (strict) | dropped | **not candidates** (unstable sign) |
| Night lights | log1p bug, eliminated | - | **ln(radiance), × 1.41 per doubling** |
| Land use within 1 km | res %, non-res %, water, trees, mix | - | **built % + built %², trees %** |
| WorldPop | eliminated (strict) | - | **not a candidate** (copy of night lights) |
| Recent building nearby | - | keep (2020-23) | **kept, × 1.78 per +5 points** |
| Polling stations within 1 km | - | keep | **kept, × 0.94 per +5 stations** |
| Village-core distance | - | keep, read carefully | **kept** (polling-station version), sign differs by rule |
| Bare ground, cropping intensity | - | keep | **kept** (now on all cells) |
| Height above drainage | - | keep (weak) | **kept, weak** (t 2.6) |
| Dynamic World built a year before | - | used as a control | **control** |
| Zoning | separate test | move in | **manufacturing × 1.99, protected × 0.53**; residential zone falls out (t 1.8) once land state is known |
| Census factors | IT %, manufacturing %, large firms % | - | **manufacturing % and large firms % only** |

Not rebuilt here: Ethan's UDISE school factors. The raw file (`data/raw/udise/`) is not on this machine.
The polling-station distance carries the same village-core signal; Ethan found the same sign flip with both.

---

## 6. Caveats

- **Association, not causation.** Every factor is measured before its period. That rules out reverse timing,
  but not omitted causes such as land prices, layout approvals or ownership.
- **Selection at |t| ≥ 1.96 is generous at n = 120,000.**
  - Factors with |t| < 3.42 are marked "weak" in the review: major road, HAND, lake distance and large-firm
    share.
  - The marginal factors can swap in and out depending on the elimination path. That is why the
    explainability screen runs to convergence.
- **High VIFs that are by design:** built share and its square (17 and 12), and CBD time with its hinge (20
  and 16). Each pair describes one curve. Read the combined rows (peak; slope beyond the knot), not the
  separate coefficients.
- The knots (35 min; the square of built share) and the explainability screen were chosen on the same data
  they are scored on. With few choices and 120,000 cells the optimism is small, but a blind test would need
  new years.

---

## 7. Files and how to rerun

| file | what |
|---|---|
| `common.py` | data loading shared by every script: the 06 sample + fixes + zones + Ethan's factors |
| `build_ee_full.py` | satellite factors at all 238,400 cells (Earth Engine; ~30 min; resumes from `ee_cache/`) |
| `01_distances.py` | the collinearity analysis of §2 (about an hour; `--figs` redraws the figures from the CSVs) |
| `02_final_model.py [strict\|persist]` | selection, screen, final table, odds figure (1-5 min) |
| `03_maps.py [strict\|persist]` | the model-vs-observed map |
| `04_rule_check.py` | the strict specification on the persistence outcome |
| `05_benchmark.py` | how good AUC 0.876 is: simpler models, LightGBM on the same factors, share of development in the top x% of open land |
| `06_report.py` | builds `FINAL_MODEL_REPORT.docx` (the Word report) from the CSVs |
| `distances/` | correlation, VIF, alone vs together, pairwise, all subsets, urban group (CSV + PNG) |
| `strict/`, `persist/` | `FINAL_TABLE.md`, `final_table.csv`, `fit.csv`, `elimination.csv`, `screened.csv`, `vif.csv`, `fig_odds.png`, `fig_map.png`; `strict/benchmark.csv`, `strict/capture.csv` |
| `FINAL_MODEL_REPORT.docx` | the report for Prof. Eluru (Word, 9 pages) |
| `rule_check.csv` | §4 (a) |

```
python experiments/feature_tests/build_local.py          # polling stations, recent change nearby (needs data/processed/polling_stations_2017_hmda.gpkg)
python experiments/feature_tests/build_network.py        # network travel times (pip install osmium; ~25 min)
python experiments/final_model/build_ee_full.py          # satellite factors (Earth Engine project exploringclass)
OPENBLAS_NUM_THREADS=4 python experiments/final_model/01_distances.py
OPENBLAS_NUM_THREADS=4 python experiments/final_model/02_final_model.py strict
OPENBLAS_NUM_THREADS=4 python experiments/final_model/02_final_model.py persist
python experiments/final_model/03_maps.py strict
python experiments/final_model/04_rule_check.py
OPENBLAS_NUM_THREADS=4 python experiments/final_model/05_benchmark.py
python experiments/final_model/06_report.py            # pip install python-docx
```

`data/processed/polling_stations_2017_hmda.gpkg` holds the 2017 stations within 5 km of HMDA (7,801). It is
built from `data/raw/voter/rudkin/telangana.csv` with the same cleaning as `scripts/change/02_trial_data.py`.
