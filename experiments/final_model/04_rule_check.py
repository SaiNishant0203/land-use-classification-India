"""
Robustness to the change rule: the final strict-rule specification (same factors) re-estimated on the
persistence-rule outcome, so the two rules can be compared factor by factor.

Usage:  OPENBLAS_NUM_THREADS=4 python experiments/final_model/04_rule_check.py
Output: experiments/final_model/rule_check.csv
"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import common as C

T = pd.read_csv(C.HERE / "strict/final_table.csv")
xs = [v for v in T["var"] if v != "const" and not v.endswith("_total") and v != "built_peak"]
rows = []
d = C.load("persist")
r = C.fit(d, xs)
per = {y: C.fit(d[d.t0 == y], [x for x in xs if x != "p2020" and not (y == 2017 and x == "lag_chg_p2")]) for y in (2017, 2020)}
auc, ll = C.cv_scores(d, xs)
for v in xs:
    s = T.set_index("var").loc[v]
    rows.append({"var": v, "strict_est": s.est, "strict_t": s.t, "persist_est": r.params[v], "persist_t": r.tvalues[v],
                 "persist_17_20": per[2017].params.get(v, np.nan), "persist_20_23": per[2020].params.get(v, np.nan),
                 "same_sign": np.sign(s.est) == np.sign(r.params[v])})
R = pd.DataFrame(rows)
R.to_csv(C.HERE / "rule_check.csv", index=False)
print(R.round(3).to_string(index=False))
print(f"strict specification on the persistence outcome: held-out AUC {auc:.4f}, log-loss {ll:.4f}; "
      f"{int(R.same_sign.sum())} of {len(R)} signs agree")
