# Going through the final factors: is each one explainable?

*For the meeting with Prof. Eluru. Final change model, strict rule, all of HMDA, 2017-2023 (README.md in this
folder). Numbers from `strict/final_table.csv`, persistence column from `rule_check.csv`.*

**How to read the effect column.** It is the odds ratio for a change you can picture. × 1.41 means the odds
of the open cell being built on within 3 years go up by 41%; × 0.40 means they fall by 60%. Every factor is
measured at or before the start of its period.

**Verdicts**
- ✓ explainable: the sign is what we expected, it holds in both periods, and the reason is simple.
- ◐ explainable, with one sentence: the sign is reversed against the factor's raw association, or it
  depends on the change rule. The sentence is in the table.
- ◆ control: in the model to keep the others honest, not a driver.
- "weak": |t| < 3.42, the BIC threshold at 120,000 cells. Significant at 1.96, as in Florida's tables, but
  the first to go in a leaner model.

![Odds ratios of the final model](strict/fig_odds.png)

## The 24 factors

| # | Factor (data, date) | Effect, strict rule | 2017-20 / 2020-23 | Persistence rule (same spec) | Why it makes sense | Verdict |
|---|---|---|---|---|---|---|
| | **Land at the start** | | | | | |
| 1 | Tree cover on the cell (our map, t0) | × 0.40 | −0.82 / −1.02 | **+0.16 (flips)** | Clearing trees costs money; wooded plots are often orchards, forest edges or government land | ✓ (strict); one of persistence's odd signs |
| 2 | Bare-ground probability, year before (Dynamic World, 2016 / 2019) | × 1.31 per +0.1 | +3.3 / +2.1 | + | Barren, uncultivated land earns no farm income and is cheap to clear. Weak on its own (t 1.1), because barren land is also common far out (rocky waste) | ✓ |
| 3 | Cropping intensity, year before (Sentinel-2 NDVI range) | × 0.88 per +0.1 | −0.88 / −1.64 | − | Actively farmed land earns an income, so owners hold on to it | ✓ |
| 4 | Already looks partly built, year before (Dynamic World "built" probability) | × 1.47 per +0.1 | +4.3 / +3.5 | + (t 39) | Construction already under way (walls, foundations) or buildings our start map missed. Keeps those cells from distorting the other factors | ◆ control |
| | **Land use within 1 km** | | | | | |
| 5-6 | Built share (residential + non-residential), with its square (our map, t0) | peak at 38% built: × 1.65 at 20%, × 1.92 at 38%, × 1.56 at 60%, × 0.89 at 80% (vs fully open) | peak 40% / 36% | same shape | Development happens at the **edge** of the built-up area. Fully open surroundings are too remote; mostly built surroundings have little land left, and what is left is leftovers | ✓ (read as one curve) |
| 7 | Trees within 1 km (our map, t0) | × 0.90 per +10 points | −0.009 / −0.012 | ≈ 0 (ns) | Forest and park surroundings are protected or remote | ✓ |
| | **Momentum** | | | | | |
| 8 | Recent building nearby: % of the 1 km window that changed in the previous period (2020-23 only) | × 1.78 per +5 points | - / +0.16 | + (ns) | Developers follow active fronts: layouts are approved in batches, roads and buyers are already there | ✓ |
| | **Urban form** | | | | | |
| 9 | Night lights within 1 km (VIIRS, t0; ln radiance) | × 1.41 per doubling | +0.52 / +0.43 | + | Brighter means more households, shops and services nearby. Also carries what WorldPop would (r 0.91) | ✓ |
| | **Accessibility** | | | | | |
| 10 | Minutes to the old CBD on the road network, **within 35 min** (OSM roads as mapped at t0) | half the time: × 0.57 | +1.09 / +0.47 | same | Inside the 35-min ring (~23 km) the old city is full and land is dear, so development is pushed outward toward the ring | ◐ |
| 11 | Minutes to the old CBD, **beyond 35 min** (total slope) | half the time: × 3.07 | −1.70 / −1.57 | same, weaker | The classic monocentric gradient: outside the city ring, closer means more demand | ✓ |
| 12 | Distance to the nearest major road (OSM, t0) | half as far: × 1.06 | −0.07 / −0.12 | − (ns) | Road frontage and access cut the cost of building. Matters outside the city (MODEL_REFINEMENT §4) | ✓ weak |
| | **Villages and settlements** | | | | | |
| 13 | Polling stations within 1 km (ECI, April 2017): settlement density | × 0.94 per +5 stations | −0.014 / −0.010 | − | Positive on its own (settled land is near the city). At the same urban intensity, dense old settlements leave small, scattered open plots with many owners, which are hard to assemble | ◐ |
| 14 | Distance to the nearest polling station (2017): the village core (gramakantham) | half as far: × 0.82 (farther = more) | +0.38 / +0.20 | **−0.17 (flips)** | Confirmed new building is greenfield layouts on fresh land **away** from village cores. The extra "changes" the persistence rule counts sit **near** village cores (village extension or map noise). Ethan found the same with UDISE schools | ◐ depends on the rule |
| | **Supply constraints** | | | | | |
| 15 | Slope (SRTM, degrees) | × 0.93 per degree | −0.066 / −0.077 | **+0.055 (flips)** | Steeper land costs more to build on | ✓ (strict); one of persistence's odd signs |
| 16 | Relief within 150 m (m) | × 0.59 per +5 m | −0.13 / −0.09 | − | Rocky, bouldery Deccan ground | ✓ |
| 17 | Height above the nearest drain (MERIT Hydro; ln) | × 1.04 per doubling | +0.03 (ns) / +0.09 | + (strong) | Low-lying, flood-prone land is avoided (Florida's flood-zone factor) | ✓ weak |
| 18 | Distance to a lake ≥ 2 ha | half as far: × 0.95 | +0.03 (ns) / +0.10 | + | Negative on its own (lakes are in the city). At the same urbanity, the land around lakes (buffers, low ground, tank beds) is held back. Same direction as factor 19 | ◐ weak |
| 19 | Within 100 m of a lake | × 0.46 | −0.97 / −0.61 | − | Full-tank-level buffers can't legally be built on | ✓ |
| 20 | Military, forest, protected or airport land | × 0.26 | −1.57 / −1.09 | − | Not available to private development | ✓ |
| | **Jobs (Economic Census 2013)** | | | | | |
| 21 | Manufacturing, % of jobs within ~5 km | × 0.92 per +10 points | −0.011 / −0.006 | ≈ 0 (ns) | Positive on its own (industry is near the city). At the same urban intensity, industrial surroundings (pollution, trucks) are not where housing layouts go. Contrast factor 23: land **zoned** for industry does get built | ◐ |
| 22 | Establishments with 100+ workers, % of jobs within ~5 km | × 1.07 per +10 points | +0.007 / +0.006 | ≈ 0 | Large employers (IT parks, pharma) anchor development around them | ✓ weak |
| | **Master plan 2031 zones (base: conservation / agriculture)** | | | | | |
| 23 | Manufacturing zone | × 1.99 | +0.70 / +0.68 | + | Industrial parks and warehouses are built out on land zoned for them | ✓ |
| 24 | Protected green / water / special zone | × 0.53 | −0.64 / −0.63 | − | Not meant for building | ✓ |
| | **Design variables (always kept)** | | | | | |
| - | District (base Rangareddy) | Medak × 1.62; others ns | | | Pre-2016 district of the nearest 2017 polling station; picks up regional differences | - |
| - | 2020-23 (vs 2017-20) | × 0.77 | | ≈ 1 | Fewer conversions in 2020-23 at the same factor values (COVID slowdown in 2020-21?) | - |

**Count (24 factors, the built-share pair counted as two):** 18 ✓ (3 of them weak), 5 ◐ (1 weak), 1 ◆. No
factor has a sign we can't explain under the strict rule.

## Factors we considered and left out

| factor | why it is not in the final model | where |
|---|---|---|
| Straight-line distance to the CBD and ORR | replaced by network travel time (r 0.92-0.95; network fits better) | README §2.4 |
| Network time to the nearest ORR interchange | eliminated (t 0.6): correlates 0.85 with "beyond 35 min from the CBD", because the ORR runs along that ring. We can't separate the two | README §1.5 |
| Distance / time to the airport, HITEC City / FD; distance to a metro station | sign flips depending on which other distances are in (negative in 47-56% of 64 subsets, almost never significant) | README §2.4 |
| WorldPop | near-copy of night lights (r 0.91); flips to negative next to them | README §2.6 |
| Residential %, non-residential %, land-use mix | built from the same 1 km shares; they reverse each other. Replaced by built share + its square | README §2.6 |
| Distance to the dense city; "inside the dense city" | eliminated (t −0.7) once built share is in (r −0.81); the dummy is covered by the square term | README §3.1 |
| Water within 1 km | eliminated (t −0.5) | `strict/elimination.csv` |
| Elevation; inside GHMC | explainability screen: signs we can't explain | README §3.2 |
| Road length in the 4 km window; people per km² in the village | automatic screen: weak, and against both theory and their own raw sign | README §3.2 |
| Literacy, SC / ST, farm workers, vehicle ownership; workers within 5 km, worker density, IT share | eliminated (|t| < 1.96) | `strict/elimination.csv` |
| Residential, peri-urban, commercial, public zones; GO 111 (zone and 10 km circle) | eliminated (residential zone t 1.8: once the land's state is known, the zone adds little) | `strict/elimination.csv` |
| Cropland probability, scrub, grass, dry-season NDVI, water history | Ethan's tests: overlap with cropping intensity, or unstable | `experiments/feature_tests/RESULTS.md` |
| OSM shops / amenities, school and clinic distance, inside the ORR, UDISE schools | Ethan's tests: uneven OSM coverage or not significant (UDISE not rebuilt here) | same |

## Questions for the meeting

1. **The Dynamic World "built" control** (factor 4) is the largest single gain (AUC +0.017). Do we keep it as
   a control, or report the model without it as the main one? Without it, AUC is 0.859 and no other factor
   changes sign.
2. **Village-core distance** (factor 14) flips between the change rules. Keep it with the explanation, or
   leave it out until the eyeball check settles the rule?
3. **The four weak factors** (major road, height above drainage, lake distance, large-firm share): keep them
   at |t| ≥ 1.96 like Florida's tables, or use the stricter 3.42 for a leaner table?
4. **The four screened factors:** can anyone explain elevation, inside GHMC, road length or village density?
   If so, they can go back in. Fit gain: BIC −33, AUC +0.0003.
5. **ORR:** is "can't be separated from the 35-minute ring" acceptable for the paper, or should we try a
   design that can separate them (for example, interchanges opened in different years)?
