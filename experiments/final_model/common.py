"""
Shared data loading for the final change model (experiments/final_model).

load(rule) returns the 120,000-cell HMDA sample of one change rule with every candidate factor:
  - the census-mode factors of scripts/change/06_table18.py (prep), with night lights fixed to ln(radiance)
    (the log1p bug found on 18 Nov, MODEL_REFINEMENT.md §3.1)
  - the refinement terms of scripts/change/13_refine.py: inside the dense city, CBD hinge beyond 20 km,
    mix hinge above 0.5
  - master-plan zone dummies (base: conservation / agriculture)
  - Ethan's new factors (experiments/feature_tests, branch exp/change-model-new-factors), rebuilt here:
      feat_local.parquet    polling stations (ln_d_ps, ps_1km), lagged momentum (lag_chg_pct), OSM POIs
      feat_network.parquet  network travel time to the CBD / ORR / HITEC on the dated OSM road network
      feat_ee_full.parquet  Dynamic World, NDVI amplitude, HAND at every sampled cell (build_ee_full.py)
    missing files are skipped with a message.

rule: "strict" (map + Open Buildings agree, OUTCOME=both) or "persist" (built in the last two yearly maps).
"""
import contextlib, importlib.util, io, os, sys, warnings
from pathlib import Path
import numpy as np, pandas as pd, statsmodels.api as sm, rasterio
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GroupKFold

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT / "experiments/final_model"
FT = ROOT / "experiments/feature_tests"
RULES = {"strict": "both", "persist": "persist"}
ZONES = {"z_res": [1, 12], "z_periurban": [2], "z_mixed": [3, 6], "z_manuf": [4], "z_public": [5],
         "z_green": [8, 10, 11], "z_go111": [9], "z_none": [0]}
DISTRICTS = ["dist_medak", "dist_nalgonda", "dist_mahabubnagar", "dist_hyderabad"]
FIXED = DISTRICTS + ["p2020"]


def load_06(outcome):
    os.environ["REGION"], os.environ["OUTCOME"] = "hmda", outcome
    argv = sys.argv; sys.argv = ["06_table18.py", "census"]
    spec = importlib.util.spec_from_file_location(f"t18_{outcome}", ROOT / "scripts/change/06_table18.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    sys.argv = argv
    return m


def load(rule):
    m = load_06(RULES[rule])
    with contextlib.redirect_stdout(io.StringIO()):
        d = m.prep(pd.read_parquet(m.IN))
    d["ln_viirs"] = np.log(d.viirs_1km.clip(lower=0.002))          # bug fix: log1p(x) ~ x for radiance 0.002-1.1
    d["in_dense"] = (d.d_urban == 0).astype(int)
    d["cbd_beyond20"] = np.maximum(0, np.log(d.d_cbd + 0.1) - np.log(20))
    d["mix_above5"] = np.maximum(0, d.lu_mix_1km - 0.5)
    d["built_pct"] = d.res_pct + d.nonres_pct                       # built share of the 1 km window, %
    d["built_pct2"] = d.built_pct ** 2 / 100                        # its square, scaled so the coefficient is readable
    with rasterio.open(ROOT / "data/processed/masterplan/mp2031_zones_20m.tif") as s:
        z = s.read(1); T = s.transform
    c = ((d.x.values - T.c) / T.a).astype(int); r = ((d.y.values - T.f) / T.e).astype(int)
    d["zone"] = z[r, c]
    for k, codes in ZONES.items():
        d[k] = d.zone.isin(codes).astype(int)
    for f in (FT / "feat_local.parquet", FT / "feat_network.parquet", HERE / "feat_ee_full.parquet"):
        if f.exists():
            g = pd.read_parquet(f)
            d = d.merge(g[[c for c in g.columns if c not in d.columns or c in ("period", "x", "y")]],
                        on=["period", "x", "y"], how="left")
        else:
            print(f"[common] {f.name} not found, skipped", flush=True)
    if "lag_chg_pct" in d:
        d["lag_chg_p2"] = d.lag_chg_pct.fillna(0) * d.p2020            # recent change nearby, 2020-23 only (0 in 2017-20)
    if "tt_cbd" in d:
        for k in ("cbd", "orr", "jobs"):
            d[f"ln_tt_{k}"] = np.log(d[f"tt_{k}"] + 1)
        # network analogue of the 20 km hinge; knot at 35 min, lowest BIC of 25-50 min under both rules (DISTANCES.md)
        d["tt_cbd_beyond"] = np.maximum(0, d.ln_tt_cbd - np.log(1 + 35))
    return d


def fit(d, xs, robust=True):
    X = sm.add_constant(d[xs].astype(float), has_constant="add")
    kw = dict(cov_type="cluster", cov_kwds={"groups": d.tile.values}) if robust else {}
    return sm.Logit(d.change.values, X).fit(disp=0, maxiter=300, method="newton", **kw)


def kz_const(d, r):
    """constant corrected for the choice-based sample (King & Zeng 2001), as in 06_table18.py"""
    tau = (d.w * d.change).sum() / d.w.sum(); yb = d.change.mean()
    return r.params["const"] - np.log(((1 - tau) / tau) * (yb / (1 - yb)))


FOLDS = {}


def cv_scores(d, xs):
    """held-out AUC and log-loss, 5 folds of whole 4 km tiles (same folds for every model on the same sample)"""
    key = (len(d), int(d.change.sum()))
    if key not in FOLDS:
        FOLDS[key] = list(GroupKFold(5).split(d, groups=d.tile))
    p = np.zeros(len(d)); X = sm.add_constant(d[xs].astype(float), has_constant="add").values; y = d.change.values
    for tr, te in FOLDS[key]:
        p[te] = sm.Logit(y[tr], X[tr]).fit(disp=0, maxiter=300, method="newton").predict(X[te])
    p = p.clip(1e-9, 1 - 1e-9)
    return roc_auc_score(y, p), -np.mean(y * np.log(p) + (1 - y) * np.log(1 - p))


def transfer_auc(d, xs):
    a, b = d[d.t0 == 2017], d[d.t0 == 2020]
    xs = [x for x in xs if x not in ("p2020", "lag_chg_p2")]
    Xa = sm.add_constant(a[xs].astype(float), has_constant="add"); Xb = sm.add_constant(b[xs].astype(float), has_constant="add")
    return roc_auc_score(b.change, sm.Logit(a.change.values, Xa).fit(disp=0, maxiter=300, method="newton").predict(Xb))


def vif(d, xs):
    """variance inflation factor of each column: 1 / (1 - R2 of that column on the others)"""
    X = d[xs].astype(float).values; X = (X - X.mean(0)) / X.std(0)
    C = np.corrcoef(X, rowvar=False); Ci = np.linalg.inv(C)
    return pd.Series(np.diag(Ci), index=xs)
