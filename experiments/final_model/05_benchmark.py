"""
How good is AUC 0.876? Benchmarks for the final strict-rule model on the same cells and the same held-out folds
(5 folds of whole 4 km tiles):
  - district and period only; distance to the dense city only; the final logit;
  - LightGBM on the same 24 factors (a flexible model: how much the logit's straight-line form gives up)
and, at population scale (sampling weights), the share of all development that falls in the top x% of open land
ranked by the held-out predicted probability.

Usage:  OPENBLAS_NUM_THREADS=4 python experiments/final_model/05_benchmark.py
Output: experiments/final_model/strict/benchmark.csv, strict/capture.csv
"""
import sys
from pathlib import Path
import numpy as np, pandas as pd, statsmodels.api as sm, lightgbm as lgb
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GroupKFold
sys.path.insert(0, str(Path(__file__).parent))
import common as C

OUT = C.HERE / "strict"
T = pd.read_csv(OUT / "final_table.csv")
A = [v for v in T["var"] if v != "const" and not v.endswith("_total") and v != "built_peak"]
d = C.load("strict"); y = d.change.values; folds = list(GroupKFold(5).split(d, groups=d.tile))


def cv_logit(xs):
    p = np.zeros(len(d)); X = sm.add_constant(d[xs].astype(float), has_constant="add").values
    for tr, te in folds:
        p[te] = sm.Logit(y[tr], X[tr]).fit(disp=0, maxiter=300, method="newton").predict(X[te])
    return p


p_final = cv_logit(A)
pg = np.zeros(len(d)); X = d[A].astype(float).values
for tr, te in folds:
    m = lgb.LGBMClassifier(n_estimators=600, learning_rate=0.03, num_leaves=31, min_child_samples=100, subsample=0.8,
                           subsample_freq=1, colsample_bytree=0.8, verbose=-1, random_state=0)
    m.fit(X[tr], y[tr]); pg[te] = m.predict_proba(X[te])[:, 1]
B = pd.DataFrame([
    {"model": "district and period only", "AUC_cv": roc_auc_score(y, cv_logit(C.FIXED))},
    {"model": "distance to the dense city only (+ district, period)", "AUC_cv": roc_auc_score(y, cv_logit(["ln_d_urban"] + C.FIXED))},
    {"model": "final logit (24 factors + district, period)", "AUC_cv": roc_auc_score(y, p_final)},
    {"model": "LightGBM on the same 24 factors + district, period", "AUC_cv": roc_auc_score(y, pg)},
])
B.to_csv(OUT / "benchmark.csv", index=False)
w = d.w.values; o = np.argsort(-p_final)
cw = np.cumsum(w[o]) / w.sum(); cc = np.cumsum((w * y)[o]) / (w * y).sum()
K = pd.DataFrame([{"top_share_of_open_land": q, "share_of_development": cc[np.searchsorted(cw, q)]} for q in (0.05, 0.10, 0.20, 0.30, 0.50)])
K.to_csv(OUT / "capture.csv", index=False)
print(B.round(4).to_string(index=False)); print(K.round(3).to_string(index=False))
print("population-scale rate per 3 years: %.3f%%" % ((w * y).sum() / w.sum() * 100))
