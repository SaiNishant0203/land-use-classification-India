# [DRAFT] Paper draft: land use in the Hyderabad metropolitan region from open satellite and building data, and where open land is developed

*Working draft, 19 November 2026. Sections 1-5 are written as paper prose; section 6 is an outline only.
Every number comes from a file in this repository. The file is named in an HTML comment after each
paragraph that carries numbers (view the raw Markdown to see them). Items marked **[CHECK: …]** need a
decision or a re-run before submission. Items marked **[CITE]** need a reference.*

---

## Title (placeholder)

**Working title:** *Mapping residential and non-residential land across the Hyderabad Metropolitan
Development Authority area, 2017-2023, with open data, and modelling where open land is developed*

Alternative: *Open-data land-use maps for transport planning in an Indian metropolitan region: a
LightGBM classifier and a discrete-choice model of land development in Hyderabad*

## Abstract (DRAFT placeholder, to be rewritten when section 6 is final)

> **DRAFT.** Transport models need to know where people live and where activity takes place, but
> Indian cities rarely have current, consistent land-use maps. We map five land-use classes
> (residential, non-residential built, water, trees, other open) on a 20 m grid across the 7,649 km²
> Hyderabad Metropolitan Development Authority (HMDA) area for every year from 2017 to 2023. A
> LightGBM classifier uses 53 physical features from Sentinel-2, Google Open Buildings 2.5D Temporal
> and VIIRS night lights, and is trained on labels from OpenStreetMap as mapped at the end of each
> year, combined with agreement between global land-cover products. On 312 stratified, hand-labelled
> points the final maps reach a stratum-weighted macro-F1 of 0.65 (95% CI 0.58-0.72). Every existing
> global or national product we scored on the same points does worse (0.19-0.52). Non-residential land
> remains the hardest class (F1 0.50), and pixel-level class change between years is mostly noise.
> We then estimate a binary logit model of whether open land is developed within three years, in the
> spirit of the Florida land-use models of Eluru et al. (2025) [CITE]. *[Change-model result: one
> sentence, when section 6 is final.]*

<!-- source: RESULTS_EVERYTHING.md header (7,649 km²) and #43-#44; outputs/lu20/maps_final/CHECK.md (0.649 [0.583, 0.719], non-res F1 0.503, n = 312); outputs/lu/handlabel_eval.csv and outputs/lu/handlabel_eval_sisdp.csv (products 0.190-0.517) -->

---

## 1. Introduction (skeleton)

**Motivation**

- Travel demand models start from land use: residential land generates trips, non-residential land
  attracts them [CITE: standard four-step / activity-based references]. Land-use change models need
  the same information over several years.
- In Indian cities this information is missing, old or inconsistent. Master plans are scanned paper
  sheets; the HMDA Master Plan 2031 exists as 30 JPEG district sheets with no coordinates, approved in
  2013. Official land-use mapping at useful scale (NRSC SIS-DP 1:10,000) dates from 2016-19 and does
  not separate residential from commercial use. [CITE: NRSC; HMDA MDP 2031]
- Hyderabad is growing fast at its edge. The built share of one fringe tile (Kokapet) rose from 41%
  to 78% between 2017 and 2023, while the established centre (Lingampally) stayed at about 98% built
  in Dynamic World. [CHECK: name the product behind the Kokapet shares; RESULTS_EVERYTHING #4 does not
  say.] A land-use map of the city core alone is therefore not enough; the whole metropolitan area
  must be covered, and more than once.

<!-- source: HANDOFF.md §3 and scripts/masterplan/README.md (30 JPEG sheets, approved 2013); RESULTS_EVERYTHING.md #24 and BHUVAN_REVIEW.md (SIS-DP 2016-19, no residential/commercial class); RESULTS_EVERYTHING.md #4 (Kokapet 41% → 78%; Lingampally Dynamic World 98.8% → 98.3% built) -->

**Why existing global products do not solve this**

- Global land-cover products (Dynamic World, ESA WorldCover, Esri) have a single "built" class
  [CITE: Brown et al. 2022; Zanaga et al. 2021; Karra et al. 2021]. On one square kilometre of
  Lingampally in 2018 they called between 56% and 100% of the area built, and all four products we
  compared agreed on only 53.7% of its pixels (Figure 1).
- Products that do separate land use (EULUC-Globe, GULU, WRI intra-urban land use, GHS-BUILT-C,
  global industrial land) rely on POI or mobility data, cover only part of HMDA, or disagree with each
  other by an order of magnitude: GHS-BUILT-C calls almost no built land non-residential, while
  EULUC-Globe calls about half of it non-residential [CITE: Gong et al. 2020; EULUC-Globe 2026; Xiong
  et al. 2025; Guzder-Williams et al. 2023; Pesaresi & Politis 2023; Yoo et al. 2025].
- Even data-rich national land-use products report modest accuracy: EULUC-China reaches 61.2%
  overall accuracy at level I and 57.5% at level II [CITE: Gong et al. 2020].
- Many local studies report very high accuracy from random tile splits, which overstate accuracy when
  neighbouring pixels share training and test sets [CITE: Ploton et al. 2020; Karasiak et al. 2022;
  Meyer & Pebesma 2022]. A design-based, probability-sample assessment is the accepted alternative
  [CITE: Olofsson et al. 2014; Stehman 2014; Stehman & Foody 2019].

![Figure 1. Four 10 m land-cover products over the same 1 km² of Lingampally, 2018.](../outputs/poc/product_disagreement.png)

*Figure 1. The same square kilometre of Lingampally (2018) in four 10 m products. The share called
built ranges from 56% (GHS-BUILT-C) to 100% (Esri). Existing figure, reused from
`outputs/poc/product_disagreement.png`.*

<!-- source: RESULTS_EVERYTHING.md #7 and EXPERIMENTS_FINDINGS.md Exp A (built 56.3%-100%, agreement 53.7%); README.md §9 (tenfold disagreement GHS-BUILT-C vs EULUC-Globe); LITERATURE_REVIEW.md §2.2 (EULUC-China 61.2% / 57.5%) -->

**Contributions** (to be tightened)

1. **Annual land-use maps for a whole Indian metropolitan region.** Five classes on a 20 m grid
   across HMDA for every year 2017-2023, each cell with a class and five class probabilities, built
   only from open data.
2. **Year-dated training labels.** Labels for each year come from OpenStreetMap as it was mapped on
   31 December of that year (dated Geofabrik snapshots), not from today's map, so the labels for a
   year do not contain later development or later mapping.
3. **An honest accuracy assessment.** A stratified, hand-labelled probability sample of 325 points,
   scored with a stratum-weighted estimator, with ten existing products scored on the same points.
   The maps beat every product tested, by a wide margin on the five classes.
4. **Evidence on what drives accuracy.** Building morphology from Google Open Buildings 2.5D Temporal
   is the one input group the model cannot lose; satellite embeddings (AlphaEarth) add nothing on the
   hand labels; a U-Net does worse than LightGBM on engineered features.
5. **A clear statement of limits.** Non-residential land and year-to-year class change are not
   reliable at pixel level. We show how large these errors are, and design the change model around
   them.
6. **A discrete-choice model of land development** for HMDA, in the form of the vacant-land models
   of Eluru et al. (2025) [CITE], using the maps as the outcome (section 6, in preparation).

<!-- source: outputs/lu20/maps_final/ (7 years, 6 bands: class + 5 probabilities, scripts/lu20/12_final_maps.py); scripts/lu20/README.md (Geofabrik snapshots); data/processed/lu/LABELLING_GUIDE.md and DATA.md §3.6 (325 points); RESULTS_EVERYTHING.md #21, #22, #24, #28 -->

**Paper outline:** section 2 describes the study area; section 3 the data; section 4 the
classification method and its validation; section 5 the results and limitations of the maps; section 6
the land-development model.

---

## 2. Study area

The study area is the area under the Hyderabad Metropolitan Development Authority (HMDA), Telangana,
India. Its boundary is taken from OpenStreetMap (relation 15027443) and covers 7,649 km². It includes
the Greater Hyderabad Municipal Corporation (GHMC), the old city around Charminar, the IT and finance
cluster in the west (HITEC City, Gachibowli, the Financial District), the Outer Ring Road (ORR) and a
large rural and peri-urban belt. It spans parts of five districts as they were before the 2016
reorganisation (Hyderabad, Rangareddy, Medak, Nalgonda and Mahabubnagar). Census 2011 counts
9.86 million people in the 899 villages and towns of HMDA, and the Sixth Economic Census (2013-14)
2.62 million workers. [CHECK: confirm the 7,649 km² figure; LITERATURE_REVIEW.md §7.1 carries an older "about
7,257 km²" placeholder, and DATA.md rounds to about 7,650 km².]

<!-- source: RESULTS_EVERYTHING.md #1 (OSM relation 15027443, 7,649 km²); DATA.md §2 and §3.1; DISCRETE_CHOICE_MODELS_REPORT.md §4 (pre-2016 districts); experiments/jobs_and_census/jobs_and_census_data.md (899 villages and towns, 9.86 M people in 2011, 2.62 M workers in 2013) -->

HMDA is a useful case for three reasons. First, it grows mainly at its edge and along corridors, so
a study of land-use change must cover the whole region rather than the city core. In our final maps,
built land (residential plus non-residential) rises from 13.4% of HMDA in 2017 to 16.6% in 2023.
Second, the region's land-use planning documents are old and not digital: the HMDA Master Plan 2031
was approved in 2013 and is available only as scanned district sheets. Third, the region has a large
investment in transport infrastructure whose effect on development is a live planning question: the
ORR, with 54 interchanges in OSM, and the metro, whose 57 stations opened between November 2017 and
2020 [CITE].

<!-- source: RESULTS_EVERYTHING.md #44 (built 13.4% → 16.6%); HANDOFF.md §3 (MDP 2031 approved 2013, 30 JPEG sheets); DATA.md §3.9 (54 ORR interchange points); data/processed/lu/prox/metro_stations_opening.csv (57 stations: 24 opened 2017, 16 in 2018, 9 in 2019, 8 in 2020) -->

The analysis grid is UTM zone 44N (EPSG:32644). HMDA is covered by 556 tiles of 4 × 4 km, and the
production grid has 20 m cells, about 19.1 million of them inside HMDA. Figure 4 (section 5) shows the
2023 map of the whole area.

<!-- source: DATA.md §2 (EPSG:32644, 556 tiles); outputs/change/hmda/HMDA_RESULTS.md (19.1 M cells of 20 m) -->

**[FIGURE TO MAKE] Figure 2. Location map:** HMDA boundary, GHMC boundary, ORR and its interchanges,
old CBD, HITEC City / Financial District, airport, inset of India.

---

## 3. Data

All inputs are open and were processed in Google Earth Engine and Python. Three rules govern which
data may be used.

1. **Every input to the classifier exists separately for each year.** A layer that exists only for
   one recent date (for example today's OSM points of interest, or Open Buildings v3 polygons of
   about 2023) would carry the future into the maps of earlier years. This matters because the maps
   are later used to measure change.
2. **Training labels never come from the test set.** No training pixel or cell lies near a
   hand-labelled test point (300 m at 10 m, 400 m at 20 m).
3. **Proximity to roads, the CBD or other landmarks is kept out of the classifier.** It would make the
   later development model circular, and in a test it added nothing measurable to accuracy
   (+0.013 macro-F1 on the hand labels, 95% interval −0.013 to +0.039).

<!-- source: RESULTS_EVERYTHING.md #10 (temporal-leakage rule) and #29 (distances +0.013 [−0.013, +0.039]); scripts/lu20/02_labels.py (EXCLUDE_M = 300); scripts/lu20/common20.py (EXCL_M = 400) -->

Table 1 lists every dataset used to build and test the land-use maps.

**Table 1. Data used for the land-use classification.**

| dataset | source (Earth Engine ID or provider) | resolution | years used | role |
|---|---|---|---|---|
| Sentinel-2 L2A surface reflectance, 7 bands (B2, B3, B4, B5, B8, B11, B12) | ESA Copernicus; `COPERNICUS/S2_SR_HARMONIZED`, clouds masked with Cloud Score+ (`cs_cdf` ≥ 0.6), per-pixel annual median | 10 m (B5, B11, B12 are 20 m natively) | each year 2017-2023 | features |
| Google Open Buildings 2.5D Temporal: building cover, mean height, maximum height, fractional building count | Google Research; `GOOGLE/Research/open-buildings-temporal/v1` | 0.5 m grid, aggregated to 10 m | each year 2017-2023 (product covers 2016-2023) | features |
| VIIRS Day/Night Band annual composite, band `average` | NOAA; `NOAA/VIIRS/DNB/ANNUAL_V21` (to 2021) and `ANNUAL_V22` (from 2022) | about 500 m | each year 2017-2023 | features |
| AlphaEarth satellite embeddings, 64 dimensions | Google; `GOOGLE/SATELLITE_EMBEDDING/V1/ANNUAL` | 10 m | 2023 | features of the first 10 m model only; dropped from the final model (section 4.3) |
| OpenStreetMap land use, buildings, amenities, offices, shops | Geofabrik dated extracts `india-180101` to `india-230101` and `southern-zone-240101`, i.e. OSM as of 31 December of each year 2017-2023; the first 10 m model used OSM downloaded in September 2026 | vector polygons, rasterised at 10 m | each year 2017-2023 | training labels: residential, non-residential, and OSM forest / open land use |
| Dynamic World | Google / WRI; `GOOGLE/DYNAMICWORLD/V1`, most frequent 2023 label | 10 m | 2023 | label evidence (water, trees, open); hand-label strata; compared product |
| ESA WorldCover | ESA; `ESA/WorldCover/v200` | 10 m | 2021 | label evidence (water, trees, open); compared product |
| JRC Global Surface Water, occurrence | EC JRC; `JRC/GSW1_4/GlobalSurfaceWater` | 30 m | 1984-2021 | label evidence (water) |
| GHS-BUILT-C | EC JRC; `JRC/GHSL/P2023A/GHS_BUILT_C/2018` | 10 m | 2018 | label evidence (excludes built land from "open"); compared product |
| Hand-labelled test points | this study: 325 points of 10 m × 10 m, labelled on 2023 high-resolution imagery (Google satellite, Esri World Imagery, Google Earth Pro historical imagery) | 10 m | 2023 | accuracy assessment only |
| Existing land-use and land-cover products (Table 8) | various | 10 m to parcel | 2016-2024 | comparison only, never model input |
| Independent data for agreement checks: Esri / Impact Observatory 2017-2023, WSF 2019, Microsoft building footprints, JRC yearly water 2017 and 2020, ETH canopy height 2020, Local Climate Zones (about 2018), Overture Places (2026), WorldPop 2017 and 2020 | various | 10 m to 1 km | as listed | external validation only |

<!-- source: DATA.md §3.2 and scripts/lu/lu_common.py base_stack() (Earth Engine IDs, Cloud Score+ cs_cdf 0.6, median, VIIRS V21/V22, Open Buildings aggregation); scripts/lu20/download_snapshots.ps1 and scripts/lu20/README.md (Geofabrik snapshots); scripts/lu20/02_labels.py and scripts/lu/03b_download_products.py (land-cover label sources, Earth Engine IDs and years); DATA.md §3.6 and data/processed/lu/LABELLING_GUIDE.md (hand labels, imagery); EXTERNAL_VALIDATION_SUMMARY.md (external datasets and years) -->

**Satellite and building inputs.** The Sentinel-2 composite is the per-pixel median of all
cloud-masked scenes in the calendar year. Open Buildings 2.5D Temporal gives, for each year from 2016
to 2023, a building-presence probability, a height and a fractional building count on a 0.5 m grid,
derived from Sentinel-2 by Google [CITE: Sirko et al. 2024]. A 0.5 m cell counts as building where the
presence probability exceeds 0.5. For each 10 m pixel we store the building cover share, the mean and
maximum height of the building cells, and the sum of the fractional counts. The count is in relative
units: the Earth Engine aggregation does not preserve absolute counts, so it ranks places correctly but
is not a true number of buildings. Night lights enter as a coarse measure of activity intensity. All
layers are put on one 10 m grid of 556 tiles of 4 × 4 km, so that a pixel means the same square of
ground in every layer and year. [CHECK: confirm how many Sentinel-2 L2A scenes the 2017 composite has
over HMDA. Global L2A coverage in the archive is thinner before late 2018, so the 2017 composite may
rest on fewer scenes than later years.]

<!-- source: DATA.md §3.2 (aggregation rules, presence > 0.5); scripts/lu/README.md "Gotchas" (ob_cnt in relative units); DATA.md §2 (556 tiles) -->

**OpenStreetMap labels.** OSM in HMDA grows a lot over the study period, so the date of the OSM
extract matters. Between the end of 2017 and the end of 2023 the number of building polygons in HMDA
rose from 12,497 to 17,930, land-use polygons from 1,577 to 3,167 and amenity polygons from 459 to
1,282 (Table 2). A label taken from today's OSM would label land as residential or non-residential
before it was mapped, and sometimes before it was built. In Kollur-Tellapur, a growth area in the
west, 99.9% of the non-residential amenity area and 99.4% of the open land-use area in the 2026 OSM
were mapped after mid-2023. We therefore build the labels of each year from the Geofabrik extract
dated 1 January of the following year.

**Table 2. OSM polygons in HMDA at the end of each year, by tag used for labelling.**

| tag | 2017 | 2020 | 2023 |
|---|---|---|---|
| building | 12,497 | 15,013 | 17,930 |
| landuse | 1,577 | 2,507 | 3,167 |
| amenity | 459 | 1,029 | 1,282 |
| office | 66 | 152 | 207 |
| shop | 33 | 110 | 139 |

<!-- source: outputs/lu20/RESULTS.md "OSM as mapped at the end of each year"; RESULTS_EVERYTHING.md #41 (Kollur-Tellapur 99.9% / 99.4% mapped after mid-2023; from origin/experiments:experiments/osm2023_check/results/area_by_date.csv) -->

**Land-cover products as label evidence.** For water, trees and open land, OSM is sparse, so labels
also come from places where independent land-cover products agree (section 4.2). These products are
single dates (Dynamic World 2023, WorldCover 2021, JRC occurrence to 2021, GHS-BUILT-C 2018) and are the
same for every year. Only the OSM part and the water rule change between years.

<!-- source: scripts/lu20/02_labels.py docstring; outputs/lu20/RESULTS.md "Caveats" -->

**Hand-labelled test set.** The only independent reference data are 325 points drawn by stratified
random sampling (section 4.6). Each point is a 10 m square, labelled by eye on 2023 imagery following a
written guide. The labeller recorded a confidence of 1 (sure), 2 (probably) or 3 (guess) for each
point and whether it lies on a road. Points with confidence 3 are excluded from scoring, which leaves
313 points, 39 of them non-residential. [CHECK: the points were labelled by one of the authors, with no
second labeller; say so, and consider a blind second labelling of a subsample.]

<!-- source: data/processed/lu/LABELLING_GUIDE.md (confidence 1-3, is_road); DATA.md §3.6; RESULTS_EVERYTHING.md "Which score is which" (313 usable, 39 non-residential) and #20 (labelled 20-22 Sep by the user) -->

---

## 4. Land-use classification method

Figure 3 summarises the method. In brief: for each year, satellite and building layers are reduced to
53 features on a 20 m grid; training labels come from that year's OpenStreetMap and from agreement
between land-cover products; a LightGBM classifier is trained for each year with five random seeds;
and the class of each cell is the most probable class after averaging the five models. Accuracy is
measured in two ways: by spatial cross-validation against the (weak) OSM-based labels, and by a
stratified sample of hand-labelled points, which is the headline test.

![Figure 3. Land-use classification pipeline.](figures/fig_pipeline.png)

*Figure 3. The 20 m classification pipeline. Made for this draft (`paper/figures/make_figures.py`).*

### 4.1 Class scheme

The scheme has five classes, chosen for transport planning rather than for remote sensing (Table 3).
Residential land generates trips; non-residential built land (commercial, industrial and
institutional) attracts them; water and trees are, for planning purposes, not developable; and other
open land (farmland, barren land, grass, vacant plots, construction ground) is the stock of land that
can be developed.

**Table 3. Land-use classes.**

| code | class | includes | role in transport and land-use modelling |
|---|---|---|---|
| 1 | Residential | houses, apartments, gated communities, informal housing, village settlements | trip productions |
| 2 | Non-residential built | shops, markets, offices, IT parks, factories, warehouses, schools, colleges, hospitals, government, places of worship, bus depots | trip attractions |
| 3 | Water | lakes, tanks, rivers, reservoirs with water in the year | not developable |
| 4 | Trees / forest | continuous tree canopy outside any compound | not developable |
| 5 | Other open | farmland, barren land, rock, grass, vacant plots, dry tank beds, open construction ground | developable land |

<!-- source: data/processed/lu/LABELLING_GUIDE.md "Classes"; DATA.md §2; README.md §2 -->

The classes describe the **use of the plot or compound**, not its surface. A lawn or parking area
inside an IT campus or a factory wall is non-residential; trees inside a housing colony are
residential; a vacant plot in a laid-out residential layout with no building is other open land. A
mixed-use building takes its dominant use: a main-road shopping frontage is non-residential, a
residential lane with a small shop is residential. The same rules apply to the training labels as far
as OSM allows, and to the hand labels.

<!-- source: data/processed/lu/LABELLING_GUIDE.md "The one rule that matters" and "Edge cases" -->

The scheme deliberately stops at residential versus non-residential. A separate commercial class was
considered and rejected. Commercial use in Hyderabad is mostly mixed into the residential fabric and
is not visible at 10-20 m; OSM maps only 11.8 km² of commercial and retail land use in HMDA, against
99.9 km² of industrial land and 115.9 km² of residential land; the best global product with a
commercial class (EULUC-Globe) agrees with OSM's commercial polygons on only 32% of their area; and the
test set would contain only about 10 commercial points, far below the 50 per class that good practice
asks for [CITE: CEOS WGCV LPV 2025]. Industrial land is the only realistic sixth class, and is left
for future work.

<!-- source: WHY_NO_COMMERCIAL_CLASS.md §3 (11.8 km², 99.9 km², 115.9 km², 32%, about 10 test points, CEOS ≥ 50) and §4 (industrial as sixth class); RESULTS_EVERYTHING.md #34 -->

### 4.2 Training labels

No ground-truth land-use map exists for HMDA at this resolution, so training labels are built from
open sources. They are **weak labels**: plentiful, but not checked by hand. For each year *y* the
rules below are applied on the 10 m grid, in this order, so that a later rule overwrites an earlier
one:

1. **Other open (5):** OSM land use tagged farmland, farmyard, meadow, grass, orchard, quarry,
   brownfield, greenfield, village green or plant nursery; or pixels where ESA WorldCover (shrub, grass,
   crop or bare) and Dynamic World (grass, crops, shrub or bare) both say open and GHS-BUILT-C says not
   built. Only outside OSM residential or non-residential polygons.
2. **Trees (4):** OSM forest; or pixels where WorldCover and Dynamic World both say trees. Only
   outside OSM residential or non-residential polygons.
3. **Water (3):** for 2023, at least two of three sources agree: JRC surface-water occurrence of at
   least 80%, WorldCover water, Dynamic World 2023 water. For earlier years, JRC occurrence of at least
   80% **and** one of WorldCover or Dynamic World. JRC alone misses reservoirs filled after 2021, such
   as Kondapochamma Sagar; when JRC alone was used, the model labelled those reservoirs residential.
   The two land-cover products, on the other hand, show reservoirs that did not yet hold water in
   2017, so JRC is required for the earlier years.
4. **Residential (1):** OSM land use tagged residential, and buildings tagged as housing (house,
   apartments, detached, terrace, dormitory, bungalow and similar).
5. **Non-residential (2):** OSM land use tagged industrial, commercial, retail, education or civic;
   amenities such as schools, colleges, hospitals, clinics, police and fire stations, bus stations,
   marketplaces and places of worship; any OSM office; malls, supermarkets, department stores and
   wholesale shops; and buildings tagged commercial, industrial, office, retail, warehouse, school,
   hospital, government and similar. Painted last, so a school inside a residential colony is
   non-residential.
6. **No label (0):** everything no rule touched, and every pixel within 300 m of a hand-labelled test
   point.

<!-- source: scripts/lu20/02_labels.py (tag lists, rule order, water rules, 300 m exclusion); DATA.md §3.4; README.md §6 (Kondapochamma Sagar, reservoirs called residential); RESULTS_EVERYTHING.md #21 (JRC misses new Kaleshwaram reservoirs) -->

**From 10 m labels to 20 m training cells.** Each 20 m cell contains four 10 m label pixels. A cell
is a training candidate if at least half of its pixels carry a label; its label is then the majority
class. Cells within 400 m of a hand-labelled point are dropped. From each 4 km tile, at most 100 cells
of each class are drawn at random. This gives between 146,063 training cells (2017) and 188,557
(2023) (Table 4). The class mix of the training set is set by this sampling, not by how common each
class is on the ground; the class weights of section 4.4 correct for this.

**Table 4. Training cells per year (20 m), as drawn for the final maps.**

| year | residential | non-residential | water | trees | other open | total |
|---|---|---|---|---|---|---|
| 2017 | 23,257 | 9,633 | 2,213 | 55,383 | 55,577 | 146,063 |
| 2020 | 27,761 | 13,863 | 2,213 | 55,326 | 55,577 | 154,740 |
| 2023 | 29,324 | 15,676 | 32,650 | 55,334 | 55,573 | 188,557 |

<!-- source: scripts/lu20/common20.py (MIN_LFRAC 0.5, CAP 100, EXCL_M 400); scripts/lu20/04_train.py sample(); outputs/lu20/logs/run_20261018_0631.log (per-class counts) and outputs/lu20/maps_final/run.log (146,063 / 154,740 / 188,557 rows per seed) -->

The water counts show the effect of the stricter rule for earlier years: 2,213 water cells in 2017
and 2020, against 32,650 in 2023. This is the main cause of the under-mapping of water before 2023
(section 5.5).

**Dated versus undated OSM.** Dating the labels changes few cells but in the right places. Among 2023
cells labelled under both the dated (end of 2023) and the undated (September 2026) OSM, 0.6% change
class. However, 142,377 cells are labelled only under the 2026 OSM and 46,095 only under the dated
OSM. The first group is mostly land mapped (and often built) after 2023.

<!-- source: outputs/lu20/RESULTS.md "2023 training cells: undated (2026) vs dated (2023) OSM" -->

### 4.3 Features

For each year, twelve physical bands are downloaded on the 10 m tile grid: the seven Sentinel-2
bands, the four Open Buildings layers and VIIRS. Each band is then averaged over the four 10 m pixels
of every 20 m cell, using valid pixels only. Building height is cover-weighted (the mean of height ×
cover divided by mean cover), and the maximum building height is the block maximum. From these 20 m
layers, 53 features are computed for every cell (Table 5).

**Table 5. The 53 features of the final model.**

| group | number | features |
|---|---|---|
| Sentinel-2 bands | 7 | B2, B3, B4, B5, B8, B11, B12 |
| spectral indices | 4 | NDVI, NDBI, MNDWI, BSI |
| building layers at the cell | 4 | building cover, cover-weighted mean height, maximum height, building count (relative units) |
| night lights at the cell | 1 | VIIRS radiance |
| neighbourhood means, 4 window sizes (60, 140, 300, 620 m) | 32 | building cover, building count, mean building footprint size, mean building height, NDVI, NDBI, MNDWI, night lights |
| tallest building nearby, 2 windows (140, 300 m) | 2 | maximum building height |
| texture | 3 | standard deviation of B8 over 60 m and 140 m; standard deviation of building height over 140 m |

<!-- source: scripts/lu20/features20.py compute(); scripts/lu20/common20.py (BANDS, CFG win = [3, 7, 15, 31] cells, hmax = [7, 15], b8sd = [3, 7], small = 7); scripts/lu20/03_build_grid.py (block means, cover-weighted height, block maximum); experiments/res100 RESULTS (window sizes 60/140/300/620 m), read with `git show origin/experiments:experiments/res100/RESULTS.md` -->

The neighbourhood features carry most of the land-use information. A single cell cannot show that it
lies inside an industrial estate, but the size of the buildings around it can: a factory, an office
tower and a house differ in footprint and height. The mean footprint size is the building cover of the
window divided by its building count. Window means are computed so that cells outside the mapped area
do not pull the means towards zero, and the map is computed in strips with an overlap, so that tile
edges leave no seams.

<!-- source: scripts/lu20/features20.py (bldg_area = cov × 100 / cnt; mask-aware means; strips with halo); DATA.md §3.3 -->

**Feature groups that were dropped.** The first 10 m model also used the 64 AlphaEarth embedding
dimensions at the pixel and averaged over 150 m (181 features in all). In that 10 m model, removing all
128 embedding features changed the hand-label macro-F1 by −0.001 (95% interval −0.031 to +0.029), while removing the
building features cost −0.040 (−0.077 to −0.008). Building features are the only group the model cannot
do without. The embeddings also drift between years: an earlier land-use panel built on them moved
HMDA's predicted non-residential share from 0.025 to 0.066 and back to 0.033 across years. Since the
maps are used to study change, the embeddings were dropped. Proximity to roads and landmarks was also
kept out (section 3).

<!-- source: experiments/feature_sets/RESULTS_fs.md §2 (−0.001 [−0.031, +0.029]; −0.040 [−0.077, −0.008]); RESULTS_EVERYTHING.md #15 (0.025 → 0.066 → 0.033) and #28 -->

**Why 20 m.** A test of cell sizes on the 2023 OSM labels found no detectable loss from 10 m to 20 m
(macro-F1 0.898 against 0.896; paired difference −0.001, 95% interval −0.004 to +0.001), while a full
map at 20 m is 4.9 times cheaper to compute. Larger cells lost accuracy (−0.020 at 50 m, −0.070 at
100 m). [CHECK: a hand-label comparison of 10 m and 20 m is quoted differently in two places:
0.617 vs 0.634 in PRODUCTION_PLAN_2026-10-14.md §3, and 0.627 vs 0.622 for the physical-feature
models in outputs/lu20/RESULTS.md. Report the OSM-label result only, or rerun both on the same
points.]

<!-- source: RESULTS_EVERYTHING.md #30; origin/experiments:experiments/res100/RESULTS.md (0.898, 0.896, −0.001 [−0.004, +0.001], 4.9×, −0.020, −0.070) -->

### 4.4 Classifier

The classifier is LightGBM, a gradient-boosted decision-tree model [CITE: Ke et al. 2017]. It builds
a sequence of small trees, each correcting the errors of the trees before it. It suits this problem:
the data are tabular (one row per cell), training is fast on a CPU (the project had no CUDA GPU), and
tree ensembles remain strong on medium-sized tabular data [CITE: Grinsztajn et al. 2022]. All models
use the same settings: 400 trees, learning rate 0.05, 63 leaves per tree, 80% of rows and 60% of
features sampled for each tree. No hyperparameter tuning was done.

<!-- source: scripts/lu20/common20.py (LGB settings); README.md §7 ("no hyperparameter tuning"); LITERATURE_REVIEW.md §1.4; RESULTS_EVERYTHING.md #17-#18 (Intel Arc GPU; most deep models need NVIDIA GPU training) -->

**One model per year.** A separate model is trained for each year on that year's cells and labels.
A single model pooled over the years was tested as an alternative, on the argument that one model
would make year-to-year differences come only from the inputs. It was worse on the hand labels
(paired difference −0.045, 95% interval −0.084 to −0.007) and no more stable: 18.8% of cells changed
class between 2017 and 2020 under the pooled model and 18.9% under the year models, and 19.8% against
18.5% between 2020 and 2023.

<!-- source: outputs/lu20/RESULTS.md (pooled minus year_2023 −0.045 [−0.084, −0.007]; stability table); RESULTS_EVERYTHING.md #33 -->

**Class weights.** The training set over-represents the rare classes, by design of the sampling. The
first models used "balanced" class weights, which push the model further towards rare classes. The
final model instead re-weights the training mix towards the class shares of the map itself
(`cw_prior`). For a training set with class counts *n_c* (total *N*) and target shares *π_c*, class *c*
gets the weight

  w_c = (π_c / Σ_k π_k) / (n_c / N).

The target shares are those of the first 2023 production map: residential 9.8%, non-residential 9.1%,
water 3.0%, trees 15.2%, other open 62.9%. No information from the hand labels enters the weights.

<!-- source: scripts/lu20/12_final_maps.py prior_weight() and MAP_SHARE; outputs/lu20/retrain/RESULTS.md "Method" (shares, "no hand-label information enters the weights") -->

**Five seeds.** A run of the pipeline depends on a random seed, which decides which training cells
are drawn and how LightGBM samples rows and features. With the earlier settings, single runs scored
between 0.626 and 0.644 on the hand labels (0.637 ± 0.007 over five seeds). In a separate test with
ten seeds, 9.8% of HMDA cells changed class in at least one of the ten runs. The final maps therefore
train five models per year (seeds 1 to 5), average their class probabilities, and assign each cell the
class with the highest mean probability. Each map file stores the class and the five mean
probabilities.

<!-- source: outputs/lu20/retrain/RESULTS.md (base 0.637 ± 0.007, range 0.626-0.644; seeds 1-5); RESULTS_EVERYTHING.md #40 (9.8% of cells change in at least 1 of 10 runs; origin/experiments:experiments/seedsensitivity/RESULTS.md); scripts/lu20/12_final_maps.py (mean probability, 6-band output) -->

**How the final setting was chosen.** Thirteen variants were compared, each over the same five
seeds: three class-weighting schemes, three changes to the non-residential labels, an extra set of
281 visually checked cells at two weights, two changes to the water labels, and three combinations. Class weights
did most of the work: dropping the balanced weights raised the precision of the built classes from
0.56 to 0.60-0.61 at about the same recall. The best variant (`combo_prior`, macro-F1 0.653 ± 0.007)
also gives open or tree labels to OSM non-residential cells that have neither buildings nor paving.
That rule decides that vacant land inside industrial estates and campuses is not non-residential, a
question of definition that is still open (section 8), and the combination was chosen after seeing
the first results. The final maps therefore use `cw_prior` alone (0.646 ± 0.005), which gives most of
the gain. Because the hand labels were used for this choice, they are now a development set rather
than a blind test (section 5.5).

<!-- source: outputs/lu20/retrain/RESULTS.md (13 variants × 5 seeds; built precision 0.56 → 0.60-0.61; combo_prior 0.653 ± 0.007; cw_prior 0.646 ± 0.005; caveats); RESULTS_EVERYTHING.md #42 (decision: cw_prior used); outputs/lu20/ethan_cells/NOTE.md (281 cells) -->

### 4.5 Maps

The final models are applied to every 20 m cell of HMDA for each year from 2017 to 2023. The output
for each year is a GeoTIFF in UTM 44N with six bands: the class (1-5) and the mean probability of each
class (× 100).

<!-- source: scripts/lu20/12_final_maps.py (years 2017-2023, band layout); outputs/lu20/maps_final/ -->

### 4.6 Validation design

**Test A: spatial cross-validation on OSM labels.** HMDA is divided into blocks of 12 × 12 km (3 × 3
tiles; 74 blocks). Each block is wholly in the training or the test part of a fold, and five folds are
formed by grouped K-fold. Blocks much larger than the widest feature window (620 m) stop a model from
scoring well by recognising neighbourhoods it has already seen [CITE: Roberts et al. 2017; Ploton et
al. 2020]. Intervals come from a bootstrap of the blocks (1,000 draws). This test is still optimistic:
OSM labels cover well-mapped, clear-cut areas, their class mix is not that of HMDA, and the labels
themselves are weak and unchecked. It is used to compare model variants on a large sample, not to
report accuracy.

<!-- source: scripts/lu20/04_train.py (block_id: 12 km blocks of 3 × 3 tiles; 74 blocks; GroupKFold; B = 1000); DATA.md §3.8; scripts/lu/README.md "Rules that keep the comparison honest" -->

**Test B: a stratified, hand-labelled probability sample.** This is the headline test. 325 points
were drawn by stratified random sampling. The strata do not depend on any model we train: they come
from OSM non-residential polygons and Dynamic World 2023 (Table 6). Built-up areas
were over-sampled on purpose, because that is where the difficult cases are. The labeller did not see
the stratum of a point; the strata were kept in a separate file until labelling was finished.

**Table 6. Strata of the hand-labelled sample.**

| stratum | definition | share of HMDA (weight) | points |
|---|---|---|---|
| 1 | inside OSM non-residential polygons | 2.1% | 70 |
| 2 | Dynamic World 2023 "built", elsewhere | 22.5% | 130 |
| 3 | Dynamic World water | 3.3% | 30 |
| 4 | Dynamic World trees | 13.6% | 35 |
| 5 | everything else | 58.5% | 60 |
| | **total** | 100% | **325** |

<!-- source: DATA.md §3.6 (strata, weights, counts); data/processed/lu/LABELLING_GUIDE.md (key kept separate) -->

**Metric: macro-F1 at natural prevalence.** About two thirds of HMDA is open land, so a map that
calls everything open would reach an overall accuracy near 65% and be useless. We therefore report
macro-F1, the unweighted mean of the five per-class F1 scores, which gives each class equal weight.
Because the strata were sampled at different rates, a plain count over the points would be biased
towards built land. Each point is therefore weighted by the area share of its stratum, and the
population error matrix is estimated with the stratified estimator for strata that differ from the
map classes [CITE: Stehman 2014; Olofsson et al. 2014]:

  p̂_ij = Σ_h W_h · n_hij / n_h,

where *W_h* is the area share of stratum *h*, *n_h* its number of points and *n_hij* the number of its
points mapped as class *i* with reference class *j*. User's accuracy (precision), producer's accuracy
(recall) and F1 of each class follow from p̂. Intervals are 95% stratified bootstrap intervals
(1,000 draws; 500 for the first 10 m model), and differences between maps are paired: every map is
scored on the same bootstrap draws. Points marked as guesses (confidence 3) are left out, which leaves
313 points. The 20 m maps are scored at the cell that contains each 10 m point; one point falls
outside the 20 m map mask, so the final maps are scored on 312 points.

<!-- source: scripts/lu20/05_eval.py weighted() and boot() (estimator, B = 1000, stratified bootstrap); README.md §8 (500 resamples at 10 m; why not accuracy, about 65% open); RESULTS_EVERYTHING.md #36 conflict note (pid 77 outside the mask, n = 312); outputs/lu20/maps_final/CHECK.md (n = 312) -->

**Comparison with existing products.** Each existing product (Table 8, section 5.2) was put on the
same grid, its classes were translated to our five, and it was scored on the same points with the same
estimator. Land-cover products (Dynamic World, WorldCover, Esri) have one built class and therefore
cannot score on residential or non-residential; for a fair comparison they are also scored on four
merged classes (built, water, trees, open). Parcel-level products cover only part of HMDA and are
scored only on the points they cover. Products were used only for comparison, never as model inputs;
three of them (Dynamic World, WorldCover, JRC) helped make the water, tree and open labels, which, if
anything, favours them on those classes.

<!-- source: DATA.md §3.7; scripts/lu/README.md "Rules that keep the comparison honest"; EXTERNAL_VALIDATION_SUMMARY.md §1 (4-class comparison) -->

**Agreement with independent data.** Following the CEOS protocol, agreement with independent data is
reported separately from accuracy [CITE: CEOS WGCV LPV 2025]. Agreement shows consistency, not
correctness, because both sides have errors. We compare built-up extent and its change with Esri,
WSF 2019 and Microsoft building footprints per 1 km zone; water with JRC yearly water; trees with the
ETH canopy-height map; and the residential / non-residential split with Local Climate Zones, WorldPop
population and Overture places.

<!-- source: EXTERNAL_VALIDATION_SUMMARY.md "How to read this" -->

**Stability over time.** Real development changes a small share of land each year. The share of
cells that change class between years, and the share that change and then change back
("flip-flop", 2017 → 2020 → 2023), measure how much of the apparent change is noise.

### 4.7 A deep-learning comparison

To test whether learned image features beat engineered ones, a U-Net with a ResNet-34 encoder was
trained on the same labels and evaluated on the same spatial fold, on the 10 m 2023 data. It was run
on an Intel Arc GPU. It scored 0.845 macro-F1 on the held-out OSM-labelled pixels of that fold,
against 0.877 for LightGBM on the same 65,302 pixels. On the hand labels it reached 0.498, but it was
run on only part of HMDA and covered 78 of the 313 points, so that score is indicative only.

<!-- source: outputs/lu/unet_vs_lgbm.csv (n 65,302; 0.877 vs 0.845); outputs/lu/handlabel_eval.csv ("ours U-Net", 78 points, 0.498); README.md §9; RESULTS_EVERYTHING.md #21 (Arc GPU) -->

---

## 5. Land-use classification: results and limitations

### 5.1 Accuracy of the final maps

On the hand-labelled points, the final 2023 map reaches a stratum-weighted macro-F1 of **0.649 (95%
interval 0.583-0.719)**. Per class, F1 is 0.77 for residential, 0.50 for non-residential, 0.70 for
water, 0.42 for trees and 0.85 for other open land (Figure 5). Non-residential land is found fairly
well (producer's accuracy 0.68) but is over-predicted: only 40% of the cells the map calls
non-residential are non-residential on the ground (user's accuracy 0.40).

<!-- source: outputs/lu20/maps_final/CHECK.md and check_scores.csv (0.649 [0.583, 0.719]; F1 0.774 / 0.503 / 0.701 / 0.422 / 0.847; UA_2 0.400; PA_2 0.678; n = 312) -->

![Figure 4. Final land-use map of HMDA, 2023.](figures/fig_landuse_2023_20m.png)

*Figure 4. Final 20 m land-use map of HMDA for 2023 (`cw_prior`, mean of five seeds). Legend shares
are of all HMDA cells. For display, 2 × 2 blocks of cells are shown by their most common class. Made
for this draft from `outputs/lu20/maps_final/landuse_2023_20m.tif`.*

Table 7 traces how the score developed from the first 10 m model to the final maps. Two points stand
out. First, the OSM-label scores (0.84-0.90) are far higher than the hand-label scores (0.62-0.65);
the OSM test covers easy, well-mapped places and is not a measure of map accuracy. Second, most single
changes moved the hand-label score by less than its own uncertainty. The difference between the final
maps and the October production map is +0.005 (95% interval −0.011 to +0.018); dated labels gave
+0.024 (−0.002 to +0.054) over undated ones. Neither is claimed as an improvement in accuracy. The
gains of the final setting are in non-residential precision (0.35 → 0.40) and in stability over time
(section 5.5).

**Table 7. From the first model to the final maps.**

| model | cell | features | OSM labels | spatial CV on OSM labels (macro-F1) | hand labels (macro-F1, 95% CI) |
|---|---|---|---|---|---|
| first model, Sep 2026 | 10 m | 181 | undated (2026) | 0.898 | 0.617 [0.548, 0.693] |
| physical features only | 10 m | 53 | undated (2026) | 0.873 † | 0.626 [0.556, 0.699] † |
| production control, Oct 2026 | 20 m | 53 | undated (2026) | 0.871 | 0.622 [0.558, 0.691] |
| production, Oct 2026 (`year_2023`, one seed) | 20 m | 53 | dated, end of 2023 | 0.873 | 0.646 [0.578, 0.718] |
| production settings, 5 seeds scored singly | 20 m | 53 | dated | - | 0.637 ± 0.007 (mean ± sd) |
| `cw_prior`, 5 seeds scored singly | 20 m | 53 | dated | - | 0.646 ± 0.005 (mean ± sd) |
| **final maps: `cw_prior`, mean of 5 seeds** | 20 m | 53 | dated | - ‡ | **0.649 [0.583, 0.719]** |

† On a 120,000-pixel subsample (24,000 per class) of the 10 m training table.
‡ Not computed for the final setting. The October year models scored 0.843 (2017), 0.849 (2020) and
0.873 (2023) on their own year's OSM labels.

<!-- source: outputs/lu/cv_ablation.csv (0.8976); outputs/lu/handlabel_eval.csv (0.6165 [0.5483, 0.6928]); experiments/feature_sets/RESULTS_fs.md (0.873; 0.626 [0.556, 0.699]; subsample); outputs/lu20/RESULTS.md (osm2026_2023 0.871 and 0.622 [0.558, 0.691]; year_2023 0.873 and 0.646 [0.578, 0.718]; year models 0.843 / 0.849 / 0.873; paired +0.024 [−0.002, +0.054]); outputs/lu20/retrain/RESULTS.md (0.637 ± 0.007; 0.646 ± 0.005); outputs/lu20/maps_final/CHECK.md (0.649 [0.583, 0.719]; paired +0.005 [−0.011, +0.018]; UA_2 0.347 → 0.400) -->

[CHECK: the first 10 m model's OSM-label score is 0.898 in outputs/lu/cv_ablation.csv and
HANDOFF_2026-09-20.md, but an earlier note gave 0.891 on 326,137 held-out pixels (RESULTS_EVERYTHING
#21, "Conflict"). We use 0.898, the later and better-documented figure.]

[CHECK: the final map scores 0.649 on 312 points in outputs/lu20/maps_final/CHECK.md (4 Nov) but
0.651 on 313 points in outputs/lu20/retrain/RESULTS.md (31 Oct, "5-seed map macro-F1"). The 312-point
figure is used here; one point lies outside the 20 m map mask.]

![Figure 5. Per-class F1 on the hand-labelled points.](figures/fig_per_class_f1.png)

*Figure 5. F1 per class on the hand-labelled points: the first 10 m model (September 2026, 313
points) and the final 20 m maps (November 2026, 312 points). Non-residential land and trees remain the
weak classes. Made for this draft (`paper/figures/make_figures.py`).*

<!-- source: outputs/lu/handlabel_eval.csv (ours [ALL], conf<=2: 0.671 / 0.408 / 0.715 / 0.460 / 0.829); outputs/lu20/maps_final/check_scores.csv (0.774 / 0.503 / 0.701 / 0.422 / 0.847) -->

### 5.2 Comparison with existing products

Figure 6 and Table 8 compare our maps with ten existing products on the same hand-labelled points.
On the five land-use classes, every product scores well below our maps. The best existing product
is NRSC's SIS-DP 1:10,000 land-use map (2016-19), at 0.52 (0.45-0.60); our first 10 m model was
ahead of it by +0.103 (+0.027 to +0.181) on the same 312 points. Global land-cover products score
0.34-0.38 and the Europe-trained models (BigEarthNet, SenCLIP) 0.28-0.35. The parcel-level land-use
products cover only 19-41% of the points and score 0.19-0.45 even there.

<!-- source: outputs/lu/handlabel_eval.csv (conf<=2 rows); outputs/lu/handlabel_eval_sisdp.csv (0.517 [0.447, 0.598], n = 312); RESULTS_EVERYTHING.md #24 (paired +0.103 [+0.027, +0.181]); BHUVAN_REVIEW.md -->

![Figure 6. Macro-F1 of our maps and existing products on the hand-labelled points.](figures/fig_product_comparison.png)

*Figure 6. Stratum-weighted macro-F1 on the same hand-labelled points. (a) Five land-use classes;
products in light grey cover only part of HMDA and are scored only where they have data. (b) Four
land-cover classes, so that land-cover products are not penalised for lacking a residential /
non-residential split. Thin lines are 95% stratified bootstrap intervals. Panel (a) mixes the first
10 m model and the products (313 points) with the final 20 m maps and SIS-DP (312 points). Made for
this draft (`paper/figures/make_figures.py`).*

**Table 8. Existing products scored on the hand-labelled points (five classes, confidence ≤ 2).**

| product | year | type | share of test points covered | macro-F1 [95% CI] |
|---|---|---|---|---|
| **Ours, final 20 m maps** | 2023 | land use, 5 classes | 100% | **0.649 [0.583, 0.719]** |
| Ours, first 10 m model | 2023 | land use, 5 classes | 100% | 0.617 [0.548, 0.693] |
| NRSC SIS-DP LULC 1:10K | 2016-19 | land use (vector, 4 levels) | 99.7% | 0.517 [0.447, 0.598] |
| Dynamic World | 2023 | land cover | 100% | 0.384 [0.329, 0.445] |
| SenCLIP ViT-B/32, zero-shot | 2023 inputs | scene classifier (Europe-trained) | 89% | 0.345 [0.287, 0.410] |
| ESA WorldCover | 2021 | land cover | 100% | 0.337 [0.282, 0.408] |
| GHS-BUILT-C | 2018 | built-up, residential / non-residential | 99% | 0.301 [0.260, 0.344] |
| BigEarthNet v2 ResNet-50 | 2023 inputs | scene classifier (Europe-trained) | 100% | 0.280 [0.237, 0.330] |
| WRI intra-urban land use | 2020 | land use | 29% | 0.454 [0.362, 0.497], own coverage |
| EULUC-Globe | 2024 | parcel land use | 22% | 0.365 [0.094, 0.443], own coverage |
| GULU / PPUL-Net | 2020 | urban land use | 19% | 0.296 [0.093, 0.378], own coverage |
| Global Industrial Land | 2023 | industrial / other built / non-built | 41% | 0.190 [0.138, 0.241], own coverage |

<!-- source: outputs/lu/handlabel_eval.csv (subset conf<=2; coverage, macro_F1, macro_F1_lo, macro_F1_hi); outputs/lu/handlabel_eval_sisdp.csv; outputs/lu20/maps_final/check_scores.csv -->

[CHECK: README.md §9 and RESULTS_EVERYTHING #22 round EULUC-Globe to 0.37 and SenCLIP to 0.35; the
CSV gives 0.3646 and 0.3450, i.e. 0.36 and 0.35 (0.345 rounds either way; the figure shows 0.35). Use
one rounding rule throughout.]

[CHECK: the products were scored in the first 10 m model's evaluation (Sep). Rescoring every
product with `scripts/lu20/` against the final maps, on exactly the same 312 points, would make
Figure 6 a single, clean comparison.]

The five-class comparison is unfair to land-cover products: they have a single built class, so their
residential and non-residential F1 is zero by construction. On four merged classes (built, water,
trees, open), the October 20 m production map scores 0.673 (0.599-0.753), against 0.619 for
WorldCover 2021, 0.614 for Dynamic World 2023 and 0.556 for Esri 2023. The paired differences are
+0.117 (+0.070 to +0.168) over Esri, +0.058 (+0.026 to +0.092) over Dynamic World and +0.054
(−0.014 to +0.122) over WorldCover. Our map is therefore clearly ahead of Esri and Dynamic World and
level with WorldCover. On built versus not built alone, WorldCover (F1 0.79) and WSF 2019 (0.73) are as
good as or better than our map (0.71). Our map over-predicts built land: its built precision is 0.57
at a recall of 0.96. Yards, vacant land inside estates and construction ground are called built.

<!-- source: outputs/lu20/external/handlabels_products.csv and handlabels_paired.csv; EXTERNAL_VALIDATION_SUMMARY.md §1 -->

[CHECK: the four-class comparison was run on the October production map (`year_2023`, balanced
class weights), not on the final `cw_prior` maps, whose built precision should be higher (0.60-0.61 in
outputs/lu20/retrain/RESULTS.md). Rerun `scripts/lu20/08_external.py` on `maps_final` before
submission.]

The same picture holds on the OSM-labelled pixels, where each product can be scored on its own
coverage against our model on exactly the same pixels (Table 9). Every product scores between 0.16
and 0.51; our first 10 m model scores 0.82-0.90 on the same pixels.

**Table 9. Existing products against OSM-based labels, each on its own coverage, with the first 10 m
model on the same pixels.**

| product | HMDA coverage of labelled pixels | product macro-F1 | ours, same pixels |
|---|---|---|---|
| GULU / PPUL-Net 2020 | 11% | 0.506 | 0.824 |
| SenCLIP zero-shot | 94% | 0.505 | 0.899 |
| EULUC-Globe 2024 | 12% | 0.380 | 0.828 |
| WRI intra-urban 2020 | 16% | 0.323 | 0.825 |
| BigEarthNet v2 | 100% | 0.283 | 0.898 |
| GHS-BUILT-C 2018 | 99.7% | 0.244 | 0.898 |
| Global Industrial Land 2023 | 26% | 0.164 | 0.848 |

<!-- source: outputs/lu/audit_products.csv (coverage, macro_f1, ours_same_px_macro_f1); RESULTS_EVERYTHING.md #21 -->

GULU was trained on OSM labels, and Dynamic World and WorldCover helped make our water, tree and open
labels, so this test favours them; Dynamic World and WorldCover are left out of Table 9 for that
reason. Two further observations explain the poor showing of the land-use products in Hyderabad.
GHS-BUILT-C calls almost no built land non-residential, while EULUC-Globe calls about half of it
non-residential, a roughly tenfold disagreement. And the Europe-trained BigEarthNet model labels dense
old-city housing as "industrial".

<!-- source: scripts/lu/README.md "Rules that keep the comparison honest"; README.md §9 "Observations about existing products" -->

The U-Net (section 4.7) also did worse than LightGBM: 0.845 against 0.877 on the same held-out
fold. Engineered building features did better than features learned from the imagery, consistent
with the tabular-data literature [CITE: Grinsztajn et al. 2022].

<!-- source: outputs/lu/unet_vs_lgbm.csv -->

### 5.3 What the model relies on

Building morphology is the input that matters. In a 10 m feature ablation on OSM labels, Sentinel-2
alone reached 0.829, adding building morphology and night lights raised this to 0.875, and the
AlphaEarth embeddings alone reached 0.872 (Table 10). On the hand labels, only the building features
could not be removed without a clear loss (−0.040). The features with the largest share of the
model's total gain in the first 10 m model were short-wave infrared reflectance (B11, 13%), greenness
within 70 m (9%) and building counts within 150 m (8%) and 70 m (5%). The building features help most
in separating residential from non-residential land: residential F1 on OSM labels rose from 0.82 to
0.91 and non-residential F1 from 0.58 to 0.68 when they were added.

**Table 10. Feature ablation, first 10 m model (spatial CV on OSM labels, 393,098 pixels).**

| features | number | macro-F1 | residential F1 | non-residential F1 |
|---|---|---|---|---|
| Sentinel-2 only | 25 | 0.829 | 0.82 | 0.58 |
| + building morphology + night lights | 53 | 0.875 | 0.91 | 0.68 |
| AlphaEarth embeddings only | 128 | 0.872 | 0.88 | 0.65 |
| all features | 181 | 0.898 | 0.92 | 0.72 |

<!-- source: outputs/lu/cv_ablation.csv; README.md §7 (gain shares) and §8 (ablation table); experiments/feature_sets/RESULTS_fs.md §2 (−0.040 [−0.077, −0.008]) -->

[CHECK: feature importance has not been computed for the final 53-feature 20 m model. Add a gain or
SHAP ranking for one of the final `cw_prior` models.]

### 5.4 Land-use composition and agreement with independent data

Table 11 gives the class shares of HMDA in the final maps for every year. Built land grows from
13.4% of HMDA in 2017 to 16.6% in 2023, residential from 7.3% to 9.4% and non-residential from 6.1% to
7.2%. Mapped water rises from 0.8% to 3.0%, but most of this jump is an artefact of the label rule for
earlier years (section 5.5).

**Table 11. Class shares of HMDA in the final maps (% of 20 m cells).**

| year | residential | non-residential | water | trees | other open |
|---|---|---|---|---|---|
| 2017 | 7.3 | 6.1 | 0.8 | 11.7 | 74.2 |
| 2018 | 7.6 | 6.3 | 0.8 | 11.9 | 73.4 |
| 2019 | 8.2 | 6.3 | 0.5 | 11.7 | 73.4 |
| 2020 | 8.6 | 6.4 | 0.6 | 11.9 | 72.5 |
| 2021 | 8.8 | 6.7 | 1.5 | 11.9 | 71.1 |
| 2022 | 9.0 | 6.9 | 1.7 | 11.8 | 70.6 |
| 2023 | 9.4 | 7.2 | 3.0 | 11.8 | 68.7 |

<!-- source: outputs/lu20/maps_final/CHECK.md "Final maps, every year 2017-2023"; RESULTS_EVERYTHING.md #44 (13.4% → 16.6%) -->

These are map shares, not area estimates. The hand-labelled sample gives an independent, design-based
estimate of the true composition of HMDA in 2023: 5.4% residential, 4.0% non-residential, 3.7% water,
17.3% trees and 69.6% other open land. The map's built shares are well above these, in line with its
low built precision. [CHECK: compute error-adjusted area estimates with confidence intervals for the
final map, following Olofsson et al. (2014), and report them next to the map shares.]

<!-- source: outputs/lu/handlabel_eval.csv, column ref_share_1_2_3_4_5 for subset conf<=2 (0.054/0.040/0.037/0.173/0.696) -->

Against independent data, the October production maps agree well on where built land is, and
moderately on how it changed. Built-up share per 1 km zone correlates with Esri at Spearman ρ 0.91-0.93
(2017-2023), with WSF 2019 at 0.92 and with Microsoft building cover at 0.64; Open Buildings itself
agrees with Microsoft at only 0.60. Built-up change from 2017 to 2023 per zone correlates with Esri's
own change at ρ 0.62 and with Open Buildings cover change at 0.61, while Esri and Open Buildings agree
with each other at only 0.52. The residential / non-residential split behaves as expected for urban
form and population: our non-residential cells fall 8.0 times more often than our residential cells in
the "large low-rise" Local Climate Zone (factories, warehouses, malls) in 2017, and population follows
our residential building volume (ρ 0.61) but not our non-residential volume (ρ about 0). It does not
match the location of businesses: Overture places fall in our non-residential cells less often than
chance (lift 0.86-0.90). The map finds large-footprint non-residential land (industrial estates,
campuses, IT parks) but not street-level commerce, which is mostly mixed into residential areas. For
transport modelling, the map can supply trip productions and large attractors; retail and service
attractions need another source, such as POI density.

<!-- source: EXTERNAL_VALIDATION_SUMMARY.md §2, §4, §5 and "The one-paragraph version"; outputs/lu20/external/RESULTS_external.md; outputs/lu20/worldpop/RESULTS_worldpop.md -->

[CHECK: all agreement statistics above are for the October production maps (`outputs/lu20/maps/`), not
the final maps. Rerun `scripts/lu20/08_external.py` and `07_worldpop_check.py` on `maps_final`.]

Two class-level checks led to changes. Trees were over-mapped in October (15-20% of HMDA, against
11.8% canopy of 5 m or more in the ETH canopy-height map for 2020); the final maps, with `cw_prior`
weights, map 11.7-11.9%. Water in 2017 and 2020 remains under-mapped (section 5.5).

<!-- source: EXTERNAL_VALIDATION_SUMMARY.md §3 (15-20% vs 11.8%); outputs/lu20/maps_final/CHECK.md (trees 11.7-11.9%) -->

### 5.5 Limitations

**Non-residential land is the hardest class.** Its F1 is 0.50 in the final maps, and 60% of the cells
mapped as non-residential are something else on the ground. There are three main reasons. First, the
definition of the class differs between sources: open ground inside campuses and industrial compounds
is non-residential in OSM but open or trees in the hand labels. Of 53 hand-labelled points inside OSM
non-residential polygons, the labeller called 16 non-residential, 21 open and 13 trees, while the model
called 36 non-residential; 32 of the 34 open or tree points have no building in the cell. About 30% of
the 2023 OSM non-residential training cells (105,541 of 349,680) have neither a building nor paving.
Second, use is often invisible from above: shops under homes, home businesses and offices in towers
that look like apartment blocks. Third, buildings are small relative to the cells: a typical building
is only 1.5-2 Sentinel-2 pixels wide. The score is also fragile: 14 heavily weighted points move
non-residential F1 between 0.46 and 0.63, and the test set has only 39 non-residential points, below the
50 per class that good practice asks for.

<!-- source: outputs/lu20/maps_final/CHECK.md (F1_2 0.503, UA_2 0.400); README.md §11 item 2 (three causes; 1.5-2 pixels); RESULTS_EVERYTHING.md #38 (53 points: 16 / 21 / 13, model 36; 32 of 34; 14 points move non-res F1 0.46 → 0.63); outputs/lu20/retrain/RESULTS.md (105,541 of 349,680); WHY_NO_COMMERCIAL_CLASS.md §3(d) (39 points, CEOS ≥ 50) -->

**Pixel-level class change between years is mostly noise.** In the final maps, 13.1% of HMDA cells
change class between 2017 and 2020 and 14.2% between 2020 and 2023; 4.6% change and then change back
(2017 → 2020 → 2023). From one year to the next, 8.8-10.3% of cells change class, and 0.5-0.7% of all
cells go from built to trees or open each year, which almost never happens on the ground. Real
development is far smaller: following cells through the yearly maps suggests that about 1.4% of open
land is developed in three years [CHECK: this rate depends on the change rule that is still being
settled; see section 6]. The finding is not specific to the final model. With the first 10 m model,
24% of the cells of a stable, fully built 2 × 2 km window (Lingampally) changed class between 2017 and
2023, close to the 32% in a window with a construction boom (Gachibowli / Financial District) (Figure
7). Building data behave correctly in the same windows: Lingampally's building volume was flat (2.06
to 2.16 m³/m²) while mean building height in Gachibowli rose from 19.1 m to 27.0 m. The final setting
reduced the noise (from 18.5-18.9% to 13.1-14.2% per three years, and flip-flop from 6.5% to 4.6%) but
did not remove it. We therefore never difference two hard-class maps to measure change; the change
model in section 6 uses the persistence of classes across the yearly maps together with Open Buildings.

<!-- source: outputs/lu20/maps_final/CHECK.md (13.1% / 14.2%; flip-flop 4.6%; annual changed 8.8-10.3%; built_to_open 0.54-0.73%; production 18.5-18.9%, flip-flop 6.5%); RESULTS_EVERYTHING.md #53 (about 1.4% of open land per 3 years) and #23 (24% / 32%; volume 2.06 → 2.16 m³/m²; height 19.1 → 27.0 m) -->

![Figure 7. Lingampally, 2 × 2 km: Sentinel-2 and first-model land use in 2017, 2020 and 2023.](../outputs/lu/change/Lingampally_maps.png)

*Figure 7. A stable, fully built 2 × 2 km window (Lingampally). Top: Sentinel-2 in 2017, 2020 and
2023, and the class change 2017 → 2023. Bottom: the first 10 m model applied to each year's inputs.
About a quarter of the cells change class although little changed on the ground. Existing figure,
reused from `outputs/lu/change/Lingampally_maps.png` (its class colours differ from Figure 4).*

**Water before 2023 is under-mapped.** The final maps show 0.8% water in 2017 and 0.6% in 2020,
against 1.7% and 2.5% in JRC yearly water (seasonal and permanent) and 1.5% and 1.1% in Esri. The
stricter water rule for earlier years left only 2,213 water training cells in 2017 and 2020 (Table 4).
A fix that takes the 2017 and 2020 water labels from JRC yearly water raised agreement with JRC from F1
0.63 / 0.37 to 0.73 / 0.63, but only in combination with class weights, and it is not in the final
maps. Part of the rise to 3.0% in 2023 is probably real (reservoirs filled after 2021, such as
Kondapochamma Sagar), but its size is not known. [CHECK: Kondapochamma Sagar is named in README.md §6
as a reservoir the model once called residential; confirm it lies inside HMDA, or name a reservoir
that does.]

<!-- source: outputs/lu20/maps_final/CHECK.md (0.8%, 0.6%); outputs/lu20/retrain/RESULTS.md (JRC 1.7% / 2.5%; F1 0.63 / 0.37 → 0.73 / 0.63 with combo_prior); EXTERNAL_VALIDATION_SUMMARY.md §3 (Esri 1.5% / 1.1%); RESULTS_EVERYTHING.md #43 (water2 not in cw_prior) -->

**The labels of earlier years are only partly dated.** Only the OSM part of the labels and the water
rule change between years; the land-cover evidence (Dynamic World 2023, WorldCover 2021, JRC to 2021,
GHS-BUILT-C 2018) is the same for every year. OSM history also reflects mapping effort: fewer polygons
in 2017 means fewer labels, not less land use.

<!-- source: outputs/lu20/RESULTS.md "Caveats" -->

**The test set is small, single-year and no longer blind.** The 313 usable points are for 2023 only,
so the maps of 2017-2022 are checked only by OSM-label cross-validation and by their stability. The
points were used to choose between model variants (section 4.4), so their score is a development
score; the intervals are not adjusted for the 13 variants compared. A new, blind sample is needed for
the final accuracy statement, ideally with about 60 more non-residential points and the non-residential
sub-type recorded. The 20 m maps are also scored at the cell containing each 10 m point rather than at
a 20 m reference unit.

<!-- source: RESULTS_EVERYTHING.md "Which score is which" (development set since 31 Oct; blind sample needed); outputs/lu20/retrain/RESULTS.md "Caveats" (13 comparisons); WHY_NO_COMMERCIAL_CLASS.md §4 (about 60 non-residential test points); outputs/lu20/RESULTS.md "Caveats" (scored at the cell containing each 10 m point) -->

**Other limits.** No hyperparameter tuning was done. The hand labels come from one labeller. The
Sentinel-2 composite for 2017 may rest on fewer scenes than later years (section 3).

---

## 6. Land-use change model (outline only)

> **Being finalised.** The final model and its factor table are in `experiments/final_model/`, which
> another author is completing now. This section is a skeleton of headings only. No results are
> written here on purpose; fill them in from the final run.

### 6.1 Question and template
- Where is open land developed, and what drives it?
- Template: the binary logit models of land-use change in the Florida land-use report of Eluru et al.
  (2025) [CITE]; Table 18 (single-family residential parcels) and Table 94 (vacant residential land)
  as the layout. State which table the HMDA model mirrors.

### 6.2 Unit of analysis, periods and sample
- 20 m cells of the final maps that are open land at the start of a period.
- Periods: 2017 → 2020 and 2020 → 2023.
- Sampling design and sample size.

### 6.3 Outcome: what counts as development
- Why the outcome is not the difference of two class maps (section 5.5).
- The rule chosen (two-source, persistence, or a middle rule combining persistence with Open
  Buildings gain), and why.
- Development rate under the chosen rule.

### 6.4 Explanatory factors, all measured at the start of the period
- Candidate groups, to confirm against the final model:
  - existing land use nearby;
  - accessibility: old CBD, ORR interchanges, major roads, metro, airport, IT cluster (straight-line
    or network travel time);
  - terrain and water: slope, lake beds, drainage;
  - planning: HMDA Master Plan 2031 zones;
  - population and jobs: Census 2011, Sixth Economic Census (2013-14);
  - transport supply: bus stops.
- Factor table: definition, source, year, unit (Table 12, to make).

### 6.5 Model specification and estimation
- Binary logit; variable selection rule; standard errors clustered by tile.
- Reporting: coefficients, t-statistics, odds ratios with 95% intervals; effect sizes as well as
  significance, given the large sample.

### 6.6 Validation
- Fit (ρ²), spatially cross-validated AUC, calibration.
- Consistency across subregions and periods; added fit by factor group.

### 6.7 Results
- Final factor table (Table 18 / Table 94 layout). *To be written from `experiments/final_model/`.*

### 6.8 Implications for transport planning
- *To be written.*

---

## 7. Figures and tables to make

**Figures**

| no. | content | status | file |
|---|---|---|---|
| 1 | Four land-cover products disagree on one km² of Lingampally (2018) | reused | `../outputs/poc/product_disagreement.png` |
| 2 | Location map: HMDA, GHMC, ORR and interchanges, old CBD, HITEC / Financial District, airport, metro, India inset | **to make** | - |
| 3 | Classification pipeline | made for this draft | `figures/fig_pipeline.png` |
| 4 | Final 20 m land-use map, 2023 | made for this draft | `figures/fig_landuse_2023_20m.png` |
| 5 | Per-class F1, first 10 m model vs final maps | made for this draft | `figures/fig_per_class_f1.png` |
| 6 | Macro-F1 of our maps and existing products on the same points | made for this draft | `figures/fig_product_comparison.png` |
| 7 | Lingampally window: class-change noise | reused (recolour to the Figure 4 palette before submission) | `../outputs/lu/change/Lingampally_maps.png` |
| - | Close-ups of the 2023 map with high-resolution imagery: an IT park, an industrial estate, the old city, a fringe village | **to make** | - |
| - | 2017 vs 2023 map of a growth area (e.g. Kokapet), with Open Buildings height | **to make** | - |
| - | Hand-labelled points over HMDA, by stratum (sampling design) | **to make** | - |
| - | Change-model figures (development rate by distance band; odds ratios) | **to make** after section 6 is final | - |

**Tables**

| no. | content | status |
|---|---|---|
| 1 | Data used for the classification | done (section 3) |
| 2 | OSM polygons per year | done |
| 3 | Class scheme | done |
| 4 | Training cells per year and class | done |
| 5 | The 53 features | done |
| 6 | Strata of the hand-labelled sample | done |
| 7 | From the first model to the final maps | done |
| 8 | Existing products on the hand labels | done; rescore against final maps |
| 9 | Products on OSM labels, own coverage | done (10 m model only) |
| 10 | Feature ablation | done (10 m model only) |
| 11 | Class shares 2017-2023 | done |
| - | Full error matrix of the final 2023 map (stratum-weighted, with UA / PA per class) | **to make** |
| - | Error-adjusted area estimates with confidence intervals | **to make** |
| 12 | Change-model factor definitions (name, source, year, unit) | **to make** with section 6 |
| 13 | Change-model results (Table 18 / Table 94 layout) | **to make** with section 6 |

The draft figures are made by `paper/figures/make_figures.py` (run from the repository root). The
land-use map colours were checked for colour-vision deficiency with a port of the dataviz skill's
palette validator.

---

## 8. Open questions and [CHECK] items

**Decisions needed (for Prof. Eluru or the team)**

1. **Vacant land inside industrial estates and campuses.** Is it non-residential (OSM's view) or open
   land (the hand labels' view)? This decides whether the best variant (`combo_prior`, 0.653) can
   replace `cw_prior`, and how the non-residential class is defined in the paper.
2. **A new blind test sample** for the 20 m maps, with the non-residential sub-type recorded and about
   60 more non-residential points, so that the headline accuracy is not a development score.
3. **Whether to rerun the water fix** for 2017 and 2020 in the final maps before submission.
4. **Which change rule** the change model uses (section 6.3).
5. **Target journal** and therefore length: the methods section above is long and may need to move
   partly to a supplement.

**[CHECK] items in the text**

0. Kokapet built share 41% → 78% (2017-2023): name the product it comes from (section 1).
1. HMDA area: 7,649 km² (used) vs "about 7,257 km²" in LITERATURE_REVIEW.md and "about 7,650 km²" in
   DATA.md (section 2).
2. Number of Sentinel-2 L2A scenes behind the 2017 composite (section 3).
3. Single labeller for the hand labels; consider a blind second labelling (section 3).
4. 10 m vs 20 m on the hand labels: 0.617 vs 0.634 (production plan) or 0.627 vs 0.622
   (outputs/lu20/RESULTS.md) (section 4.3).
5. First 10 m model on OSM labels: 0.898 (used) vs an earlier 0.891 (section 5.1).
6. Final maps: 0.649 on 312 points (used) vs 0.651 on 313 points (section 5.1).
7. Rounding of EULUC-Globe (0.36 vs 0.37) and SenCLIP (0.34 vs 0.35) (section 5.2).
8. Products were scored in the September 10 m evaluation; rescore against the final maps on the same
   312 points (section 5.2).
9. The four-class comparison and all agreement statistics (Esri, WSF, Microsoft, LCZ, WorldPop,
   Overture) are for the October production maps, not the final maps; rerun `08_external.py` and
   `07_worldpop_check.py` on `maps_final` (sections 5.2 and 5.4).
10. Feature importance for the final 53-feature 20 m model is not computed (section 5.3).
11. Error-adjusted area estimates for the final map are not computed (section 5.4).
12. The real development rate (about 1.4% of open land in three years) depends on the change rule
    (section 5.5).
13. Kondapochamma Sagar: confirm it lies inside HMDA (section 5.5).

**Not in the repository, needed for the paper**

- Full references for every [CITE] (most are listed with links in `LITERATURE_REVIEW.md`; entries
  marked "[unverified]" there must be checked).
- A data and code availability statement (the 20 m maps for 2017-2023 are packaged in
  `outputs/lu20/for_ethan/`).
- Author contributions and acknowledgements.
