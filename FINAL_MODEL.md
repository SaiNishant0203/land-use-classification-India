# The final land-use change model for HMDA

*Built 19 November 2026; numbers checked 26 November 2026. This page is the short, complete account. The
working detail (every test and figure) is in [`experiments/final_model/README.md`](experiments/final_model/README.md),
and the factor-by-factor review for the meeting is in
[`experiments/final_model/FACTOR_REVIEW.md`](experiments/final_model/FACTOR_REVIEW.md). Results log #61 and #62.*

## 1. What the model is

A **binary logit** of whether an open 20 m cell is built on within the next 3 years, for the whole HMDA area.

- **Outcome (strict rule):** the cell is open in our land-use map at the start of the period. It counts as
  built on if, 3 years later, our map calls it built **and** Google Open Buildings shows a building gain
  there. Two sources have to agree.
- **Periods:** 2017 to 2020 and 2020 to 2023, pooled, with a period dummy.
- **Sample:** 60,000 cells per period. Changes are over-sampled, with weights to put rates back to the
  population scale. At population scale, 0.235% of open land is built on per 3 years.
- **Factors:** 24, every one measured at or before the start of its period, plus district and period
  dummies.
- **Estimation:**
  - backward elimination from 49 candidates at |t| of 1.96 or more, with standard errors clustered by
    4 km tile;
  - then an explainability screen (section 5).
- **Template:** the vacant-land models of the Florida report (Eluru et al. 2025, Tables 18 and 94).

## 2. How good is it? (Is AUC 0.87 good?)

Yes, for this kind of model it is good, and it is an honest number.

**What the AUC means.** Take one cell that was built on and one that was not. 87.6% of the time, the model
gives the built-on cell the higher probability. 0.5 is a coin toss and 1.0 is perfect.

**Why the number is honest.** It is **held-out**: the model is fitted on four fifths of HMDA and scored on
whole 4 km tiles it has never seen, five times over. A model can't score well there by memorising
neighbours.

**How it compares** (same cells, same held-out tiles):

| model | held-out AUC |
|---|---|
| district and period only | 0.59 |
| distance to the dense city only | 0.80 |
| our previous model (11 Nov) | 0.84 |
| **final model** | **0.876** |
| LightGBM (machine learning) on the same 24 factors | 0.890 |

What the comparison shows:

1. **"Near the city" does most of the work.** Distance to the dense city alone gives 0.80. The other 23
   factors add 0.08, and those factors are the ones that explain *which* land near the city gets built.
2. **The logit is close to the ceiling.** A flexible machine-learning model on the same factors reaches
   0.890, only 0.014 above the logit. The logit's simple, readable form costs very little accuracy.
3. **It holds over time.** Fitted on 2017 to 2020 alone, it predicts 2020 to 2023 at AUC 0.870.

**In planning terms:** if you rank all open land in HMDA by the model's probability:

| share of open land, highest probability first | share of all development it holds |
|---|---|
| top 5% | 42% |
| top 10% | 61% |
| top 20% | 80% |
| top 30% | 89% |

**What the AUC does not mean.**
- It ranks land; it does not say how much will be built. The rate (0.235% per 3 years) comes from the
  constant and the sampling weights, and depends on the change rule (section 6).
- It is association, not proof of cause. Every factor comes before the change, but missing causes (land
  prices, layout approvals, ownership) can sit behind them.

## 3. The 24 factors and what they do

The effect is the odds ratio for the change shown. × 1.41 means the odds of the cell being built on within
3 years rise by 41%; × 0.40 means they fall by 60%.

| group | factor | effect | why it makes sense |
|---|---|---|---|
| Land at the start | Tree cover on the cell | × 0.40 | clearing trees costs; wooded plots are often orchards, forest edges or government land |
| | Bare-ground probability, year before (Dynamic World) | × 1.31 per +0.1 | barren land earns nothing and is cheap to clear |
| | Cropping intensity, year before (Sentinel-2 greenness range) | × 0.88 per +0.1 | farmed land earns an income, so owners hold on to it |
| | Already looks partly built, year before (Dynamic World) | × 1.47 per +0.1 | **a control**: construction already started, or buildings our start map missed |
| Land use within 1 km | Built share, with its square | peaks at 38% built: × 1.92 vs fully open; × 1.65 at 20%, × 0.89 at 80% | building happens at the **edge** of the city: open country is too remote, built-up areas have no land left |
| | Trees | × 0.90 per +10 points | forest and park surroundings are protected or remote |
| Momentum | Recent building nearby (2020 to 2023 only) | × 1.78 per +5 points of the 1 km changed | developers follow active fronts |
| Urban form | Night lights | × 1.41 per doubling | more households, shops and services nearby |
| Accessibility | Travel time to the old CBD, beyond 35 min | half the time: × 3.07 | outside the city ring, closer means more demand |
| | Travel time to the old CBD, within 35 min | half the time: × 0.57 | inside the ring the old city is full, so building is pushed out toward the ring |
| | Distance to a major road | half as far: × 1.06 | road access cuts the cost of building |
| Villages | Polling stations within 1 km (settlement density) | × 0.94 per +5 stations | old dense settlements leave small plots with many owners |
| | Distance to the village core | farther: more building (half as far × 0.82) | new layouts go on fresh land away from village cores |
| Supply | Slope | × 0.93 per degree | steep land costs more to build on |
| | Relief within 150 m | × 0.59 per +5 m | rocky, bouldery ground |
| | Height above the nearest drain | × 1.04 per doubling | low, flood-prone land is avoided |
| | Distance to a lake | half as far: × 0.95 | land around lakes is held back |
| | Within 100 m of a lake | × 0.46 | lake buffers can't be built on |
| | Military, forest, protected or airport land | × 0.26 | not available for private building |
| Jobs (Economic Census 2013) | Manufacturing share of jobs within 5 km | × 0.92 per +10 points | industrial surroundings are not where housing goes |
| | Share of jobs in firms with 100+ workers | × 1.07 per +10 points | large employers anchor growth |
| Master plan 2031 | Manufacturing zone | × 1.99 | industrial parks get built out |
| | Protected green, water or special zone | × 0.53 | not meant for building |

Every factor keeps its sign in both periods. Four are weak (|t| below 3.42, the stricter BIC line at this
sample size): major road, drain height, lake distance and large firms.

![What each factor does to the odds](experiments/final_model/strict/fig_odds.png)

## 4. Where it expects development

![Model against what happened](experiments/final_model/strict/fig_map.png)

The predicted and observed rates per 3 km hexagon correlate at 0.85. The model gets the ring around the
city and the main growth corridors.

## 5. What we checked to make every factor explainable

**Prof. Eluru's question: do the distance factors distort each other?**

- We fitted all 127 combinations of the seven distances, under both change rules.
- **Stable in every combination:** dense city, old CBD, ORR and major road keep their sign and stay
  significant.
- **Unstable:** airport, HITEC City and metro flip sign depending on which other distances are in. Metro is
  almost a copy of CBD distance (r 0.88). These three are left out.
- **The same problem in the "how urban is it" group:**
  - WorldPop copies night lights (r 0.91) and flips sign next to them, so it is left out;
  - residential %, non-residential % and land-use mix reverse each other, so they are replaced by one
    built share and its square.
- **What it costs:** putting all the distances in at once barely changed the predictions. It did change what
  the individual coefficients said, and in a logit a wrong coefficient multiplies the odds. That is why it
  mattered.

**Explainability screen.** Four factors passed the significance test but had signs we couldn't explain:
elevation, inside GHMC, road length per area, and village population density. They are out. Putting all
four back would change held-out AUC by only 0.0003.

**ORR.** Travel time to an ORR interchange correlates 0.85 with "beyond 35 minutes from the CBD", because
the ORR runs along that ring. Once the ring is in the model, the ORR adds nothing, so we can't claim a
separate ORR effect.

## 6. The change rule

Our maps alone (the "persistence" rule: built in the last two yearly maps) give about 6 times more change
than the strict rule.

- **The same 24 factors on the persistence outcome:** 25 of 29 signs agree. Tree cover, slope and village
  distance flip, which are the odd signs we have seen before from map-only changes.
- **Under persistence**, the "already looked partly built" control becomes enormous (t 39). Much of that
  extra "change" was land that already looked built before the period.
- **So the strict rule is the main model.** The eyeball check of sample cells is still the proper test of
  which rule is right.

## 7. What is not in the model, and why

| factor | reason |
|---|---|
| Airport, HITEC City, metro distance | sign flips with the other distances |
| ORR travel time | can't be separated from the 35-minute city ring |
| Straight-line CBD and ORR distance | replaced by road-network travel time (fits better) |
| WorldPop | copy of night lights |
| Residential %, non-residential %, mix | replaced by built share and its square |
| Census socio-economic factors, IT jobs, residential and commercial zones, GO 111 | not significant once the above are in |
| Elevation, inside GHMC, road length, village density | signs we can't explain |

## 8. Open questions for the meeting

1. Keep the "already looks partly built" control in the main model? Without it, AUC is 0.859 and no other
   sign changes.
2. Distance to the village core flips between the change rules. Keep it, or wait for the eyeball check?
3. Four weak factors: keep them (|t| of 1.96 or more, as in the Florida tables) or use the stricter 3.42?
4. Can anyone explain elevation, inside GHMC, road length or village density? Then they can go back.
5. Is "the ORR can't be separated from the city ring" acceptable for the paper?

## 9. Files

- [`experiments/final_model/README.md`](experiments/final_model/README.md): full analysis and every figure.
- [`experiments/final_model/FACTOR_REVIEW.md`](experiments/final_model/FACTOR_REVIEW.md): the factor-by-factor
  review.
- [`experiments/final_model/strict/FINAL_TABLE.md`](experiments/final_model/strict/FINAL_TABLE.md): the table
  in the Florida Table 18 layout.
- `experiments/final_model/FINAL_MODEL_REPORT.docx`: the same content as a Word report.
- Scripts: `experiments/final_model/` (`02_final_model.py` fits the model; the README lists how to rerun it).
