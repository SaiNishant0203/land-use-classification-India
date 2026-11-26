"""
Satellite factors at EVERY sampled cell of both HMDA samples (238,400 cells), for the final model.

Ethan's build_ee.py (experiments/feature_tests) fetched a ~17,600-cell subsample per rule because of the Earth
Engine quota. This script fetches only the factors that survived his tests, plus the Dynamic World control, so
the image is lighter and the whole sample fits:

  dw_bare, dw_crops    Dynamic World V1 mean probability over year t0-1 (2016 for 2017-20, 2019 for 2020-23)
  dw_built, dw_trees   same, used as the start-state control (Dynamic World already sees the cell as partly built)
  ndvi_amp             90th - 10th percentile Sentinel-2 NDVI over t0-1 (cropping intensity)
  ln_hand              ln(1 + height above nearest drainage, m), MERIT Hydro (fixed geography)

All from the year before the period or fixed, so none overlaps the outcome period.
Batches are cached in experiments/final_model/ee_cache/ so a rerun resumes.

Usage:  python experiments/final_model/build_ee_full.py            (EE_PROJECT defaults to exploringclass)
Output: experiments/final_model/feat_ee_full.parquet  keyed by (period, x, y)
"""
import os, sys, time
from pathlib import Path
import pandas as pd, ee
from pyproj import Transformer

ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT / "experiments/final_model"
CACHE = HERE / "ee_cache"; CACHE.mkdir(parents=True, exist_ok=True)
ee.Initialize(project=os.environ.get("EE_PROJECT", "exploringclass"))
BATCH = int(os.environ.get("BATCH", 2500))
LIMIT = int(sys.argv[1]) if len(sys.argv) > 1 else None      # optional: number of batches (timing test)
BOX = ee.Geometry.Rectangle([77.9, 16.9, 79.1, 18.0])


def image(t0):
    y = t0 - 1; a, b = f"{y}-01-01", f"{y + 1}-01-01"
    dw = (ee.ImageCollection("GOOGLE/DYNAMICWORLD/V1").filterDate(a, b).filterBounds(BOX)
          .select(["bare", "crops", "built", "trees"]).mean().rename(["dw_bare", "dw_crops", "dw_built", "dw_trees"]))
    hand = ee.Image("MERIT/Hydro/v1_0_1").select("hnd").add(1).log().rename("ln_hand")
    s2 = (ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED" if y >= 2019 else "COPERNICUS/S2_HARMONIZED")
          .filterBounds(BOX).filterDate(a, b).filter(ee.Filter.lt("CLOUDY_PIXEL_PERCENTAGE", 40)))
    if y < 2019:   # L1C has no SCL; QA60 cloud bits
        s2 = s2.map(lambda im: im.updateMask(im.select("QA60").eq(0)).normalizedDifference(["B8", "B4"]).rename("ndvi"))
    else:
        def nd(im):
            scl = im.select("SCL")
            ok = scl.neq(3).And(scl.neq(8)).And(scl.neq(9)).And(scl.neq(10)).And(scl.neq(11))
            return im.normalizedDifference(["B8", "B4"]).rename("ndvi").updateMask(ok)
        s2 = s2.map(nd)
    pct = s2.reduce(ee.Reducer.percentile([10, 90]))
    amp = pct.select("ndvi_p90").subtract(pct.select("ndvi_p10")).rename("ndvi_amp")
    return dw.addBands([hand, amp])


cells = pd.concat([pd.read_parquet(ROOT / "data/processed/change" / f, columns=["period", "t0", "x", "y"])
                   for f in ("hmda_cells_census.parquet", "hmda_persist_cells_census.parquet")]).drop_duplicates(["period", "x", "y"])
cells["lon"], cells["lat"] = Transformer.from_crs(32644, 4326, always_xy=True).transform(cells.x.values, cells.y.values)
parts, n_done = [], 0
PERIODS = [int(x) for x in os.environ.get("PERIODS", "2017,2020").split(",")]   # a second process can take 2020 first
for t0 in PERIODS:
    img = image(t0); c = cells[cells.t0 == t0].sort_values(["x", "y"]).reset_index(drop=True)
    starts = list(range(0, len(c), BATCH))
    if os.environ.get("REVERSE"):          # a second process can walk the batches from the end
        starts = starts[::-1]
    for i in starts:
        f = CACHE / f"{t0}_{i:06d}.parquet"
        if not f.exists():
            if LIMIT is not None and n_done >= LIMIT:
                break
            chunk = c.iloc[i:i + BATCH]; t = time.time()
            fc = ee.FeatureCollection([ee.Feature(ee.Geometry.Point([lo, la]), {"k": int(k)})
                                       for k, lo, la in zip(chunk.index, chunk.lon, chunk.lat)])
            for attempt in range(5):
                try:
                    r = img.reduceRegions(fc, ee.Reducer.first(), scale=10, tileScale=4).getInfo()
                    break
                except Exception as e:
                    print("retry", t0, i, str(e)[:160], flush=True); time.sleep(30 * (attempt + 1))
            else:
                raise RuntimeError(f"batch {t0} {i} failed")
            rows = pd.DataFrame([ft["properties"] for ft in r["features"]]).set_index("k")
            chunk[["period", "x", "y"]].join(rows).to_parquet(f); n_done += 1
            print(t0, min(i + BATCH, len(c)), "/", len(c), f"{time.time() - t:.0f}s", flush=True)
        parts.append(pd.read_parquet(f))
if LIMIT is None and len(PERIODS) == 2:
    o = pd.concat(parts).drop_duplicates(["period", "x", "y"]); o.to_parquet(HERE / "feat_ee_full.parquet", index=False)
    print(o.describe().T[["count", "mean", "min", "max"]])
