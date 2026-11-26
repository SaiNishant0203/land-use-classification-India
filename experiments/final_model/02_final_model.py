"""
The final HMDA change model (binary logit, change vs no change of open 20 m cells, 2017-20 and 2020-23), with
the final factor list and a table built for going through each factor's explanation.

Same estimator as scripts/change/06_table18.py (cluster-robust SE by 4 km tile, King-Zeng constant, backward
elimination at |t| >= 1.96 with district and period always kept). What is new:
  - Ethan's factors (branch exp/change-model-new-factors): network travel time, recent change nearby (2020-23),
    settlement density and village-core distance (2017 polling stations), bare-ground probability, cropping
    intensity, height above drainage, with Dynamic World 'built' a year before as the start-state control
  - the 18 Nov fixes (MODEL_REFINEMENT.md): night lights on a real log scale, inside-the-dense-city dummy,
    land-use-mix hinge at 0.5, CBD hinge beyond ~20 km (here on network time: 35 min, best BIC of 25-50 min)
  - master-plan 2031 zone dummies (base: conservation / agriculture)
  - the accessibility block chosen by the collinearity analysis (01_distances.py, DISTANCES.md): only distances
    that are not near-duplicates of each other enter as candidates
  - every coefficient also as an odds ratio for a change people can picture, its expected sign and whether
    the estimate matches it in both periods; VIF of the final factors

Usage:  OPENBLAS_NUM_THREADS=4 python experiments/final_model/02_final_model.py [strict|persist]
Output: experiments/final_model/<rule>/  final_table.csv, fit.csv, elimination.csv, vif.csv, FINAL_TABLE.md,
        fig_odds.png
"""
import sys, time
from pathlib import Path
import numpy as np, pandas as pd, statsmodels.api as sm
from scipy.stats import chi2
sys.path.insert(0, str(Path(__file__).parent))
import common as C

sys.stdout.reconfigure(encoding="utf-8")
RULE = sys.argv[1] if len(sys.argv) > 1 else "strict"
OUT = C.HERE / RULE; OUT.mkdir(exist_ok=True)
T0 = time.time()
log = lambda s: print(f"[{time.time() - T0:6.0f}s] {s}", flush=True)

# (variable, label, group, unit of change for the odds ratio, expected sign, reason for the expectation)
# unit: ("half", None) = half as far / half as long (ln scale); ("x2", None) = twice as much (ln scale);
#       ("add", k) = +k units; ("dummy", None) = yes vs no
SPEC = [
    ("trees_t0", "Tree cover on the cell (vs open land)", "Land at the start", ("dummy", None), "-",
     "clearing trees costs more and wooded land is often protected"),
    ("dw_bare", "Bare-ground probability, year before (Dynamic World)", "Land at the start", ("add", 0.1), "+",
     "barren, uncultivated land is cheap to build on and earns nothing as farmland"),
    ("ndvi_amp", "Cropping intensity, year before (NDVI range)", "Land at the start", ("add", 0.1), "-",
     "actively farmed land earns an income, so owners hold on to it longer"),
    ("dw_built", "Already looks partly built, year before (Dynamic World) - control", "Land at the start", ("add", 0.1), "+",
     "construction already under way, or our start map missed buildings: a control, not a driver"),
    ("res_pct", "Residential", "Land use within 1 km (% by area; base: open land)", ("add", 10), "+",
     "new housing goes next to existing housing (services, roads, buyers' familiarity)"),
    ("nonres_pct", "Non-residential", "Land use within 1 km (% by area; base: open land)", ("add", 10), "+",
     "jobs and services nearby attract development"),
    ("built_pct", "Built (residential + non-residential), linear term", "Land use within 1 km (% by area; base: open land)",
     ("add", 10), "+", "development spreads from existing development (services, roads, buyers)"),
    ("built_pct2", "Built, squared term (% squared / 100)", "Land use within 1 km (% by area; base: open land)",
     ("add", 10), "-", "once the surroundings are mostly built, little open land is left and what is left is leftovers"),
    ("water_pct", "Water", "Land use within 1 km (% by area; base: open land)", ("add", 10), "-",
     "less buildable land around, flood risk"),
    ("trees_pct", "Trees", "Land use within 1 km (% by area; base: open land)", ("add", 10), "-",
     "forest / park surroundings are protected or remote"),
    ("lu_mix_1km", "Land-use mix (entropy 0-1), slope below 0.5", "Land use within 1 km (% by area; base: open land)",
     ("add", 0.1), "+", "mixed surroundings mean the urban edge is arriving"),
    ("mix_above5", "Land-use mix: change in slope above 0.5", "Land use within 1 km (% by area; base: open land)",
     ("add", 0.1), "-", "beyond an even mix there is little open land left to gain from"),
    ("lag_chg_p2", "Recent building nearby: % of 1 km changed in the previous period (2020-23 only)",
     "Momentum", ("add", 5), "+", "developers follow active fronts: approvals, roads and buyers are already there"),
    ("ln_d_urban", "Ln(km to the dense city, 1 km window >= 40% built)", "Urban form", ("half", None), "-",
     "closer to the built-up edge = more demand, cheaper services"),
    ("in_dense", "Inside the dense city (window itself >= 40% built)", "Urban form", ("dummy", None), "?",
     "leftover plots inside the city: in demand but often unavailable (disputes, government land)"),
    ("ln_viirs", "Ln(night lights within 1 km)", "Urban form", ("x2", None), "+",
     "brighter = more economic activity and households nearby"),
    ("ln_tt_cbd", "Ln(minutes to the old CBD on the road network), slope within 35 min", "Accessibility",
     ("half", None), "?", "inside the city ring the centre is already full, so the pull is weak or reversed"),
    ("tt_cbd_beyond", "Ln(minutes to the old CBD): change in slope beyond 35 min", "Accessibility",
     ("half", None), "-", "beyond the city ring, closer to the city = more demand (classic monocentric gradient)"),
    ("ln_tt_orr", "Ln(minutes to the nearest ORR interchange on the road network)", "Accessibility",
     ("half", None), "-", "the ORR opened up land for regional access"),
    ("ln_d_cbd", "Ln(km to the old CBD), straight line", "Accessibility", ("half", None), "-",
     "monocentric demand gradient"),
    ("cbd_beyond20", "Ln(km to the old CBD): change in slope beyond 20 km", "Accessibility", ("half", None), "-",
     "monocentric demand gradient outside the city ring"),
    ("ln_d_orr", "Ln(km to the nearest ORR interchange), straight line", "Accessibility", ("half", None), "-",
     "regional access"),
    ("ln_d_major_road", "Ln(km to the nearest major road)", "Accessibility", ("half", None), "-",
     "road frontage and access lower the cost of building"),
    ("ln_d_airport", "Ln(km to the airport)", "Accessibility", ("half", None), "-",
     "airport-led growth corridor (south)"),
    ("ln_tt_jobs", "Ln(minutes to HITEC City / Financial District on the road network)", "Accessibility",
     ("half", None), "-", "IT jobs drive housing demand in the west"),
    ("ln_d_jobs", "Ln(km to HITEC City / Financial District), straight line", "Accessibility", ("half", None), "-",
     "IT jobs drive housing demand"),
    ("ln_d_metro", "Ln(km to the nearest open metro station)", "Accessibility", ("half", None), "-",
     "rail access raises land value"),
    ("road_10km", "Road length in the 4 km x 4 km window (10 km)", "Accessibility", ("add", 1), "+",
     "denser road network = better access"),
    ("ps_1km", "Polling stations within 1 km, 2017 (settlement density)", "Villages and settlements", ("add", 5), "-",
     "around dense old settlements the open land left is small, fragmented or held by many owners"),
    ("ln_d_ps", "Ln(km to the nearest polling station, 2017: the village core)", "Villages and settlements",
     ("half", None), "?", "two pulls: village extension (closer = more) vs greenfield layouts (away from villages)"),
    ("slope_deg", "Slope (degrees)", "Supply constraints", ("add", 1), "-", "steeper land costs more to build on"),
    ("relief_m", "Relief within 150 m (m)", "Supply constraints", ("add", 5), "-", "rocky, uneven ground (Deccan boulders)"),
    ("elev_100m", "Elevation (100 m)", "Supply constraints", ("add", 1), "?", "no clear expectation; proxy for the plateau vs valleys"),
    ("ln_hand", "Ln(1 + height above the nearest drain, m)", "Supply constraints", ("x2", None), "+",
     "low-lying land floods and is avoided (Florida's flood-zone factor)"),
    ("ln_d_lake", "Ln(km to a lake >= 2 ha)", "Supply constraints", ("half", None), "?",
     "lake views attract, lake beds and buffers are restricted"),
    ("near_lake", "Within 100 m of a lake", "Supply constraints", ("dummy", None), "-",
     "lake full-tank-level buffers cannot legally be built on"),
    ("restricted", "Military, forest, protected or airport land", "Supply constraints", ("dummy", None), "-",
     "not available to private development"),
    ("go111", "GO 111 zone (within 10 km of Osman / Himayat Sagar)", "Supply constraints", ("dummy", None), "-",
     "the government order restricts building to protect the reservoirs"),
    ("ln_wp", "Ln(WorldPop people per km2)", "Population", ("x2", None), "+", "more people nearby = more housing demand"),
    ("ln_jobs_5km", "Ln(workers within ~5 km)", "Jobs, Economic Census 2013", ("x2", None), "+", "job access"),
    ("ln_jobdens_vill", "Ln(workers per km2 in the village / town)", "Jobs, Economic Census 2013", ("x2", None), "+", "local job density"),
    ("it_pct_5km", "Software / IT services (% of jobs within ~5 km)", "Jobs, Economic Census 2013", ("add", 10), "+",
     "IT-led housing demand"),
    ("manuf_pct_5km", "Manufacturing (% of jobs within ~5 km)", "Jobs, Economic Census 2013", ("add", 10), "?",
     "industrial areas attract worker housing but repel middle-class housing"),
    ("large_pct_5km", "Establishments with 100+ workers (% of jobs within ~5 km)", "Jobs, Economic Census 2013",
     ("add", 10), "+", "large employers anchor development"),
    ("ln_popdens_vill", "Ln(people per km2 in the village / town)", "Village / town, Census 2011 and SECC", ("x2", None), "+", "demand"),
    ("scst_pct", "SC / ST (% of people)", "Village / town, Census 2011 and SECC", ("add", 10), "?", "land tenure (assigned lands)"),
    ("lit_pct", "Literacy rate (% aged 7+)", "Village / town, Census 2011 and SECC", ("add", 10), "+", "socio-economic status"),
    ("agri_pct", "Agricultural workers (% of workers)", "Village / town, Census 2011 and SECC", ("add", 10), "-", "rural economy"),
    ("veh23_pct", "Households with a two- or three-wheeler (%)", "Village / town, Census 2011 and SECC", ("add", 10), "+", "income"),
    ("veh4_pct", "Households with a four-wheeler (%)", "Village / town, Census 2011 and SECC", ("add", 10), "+", "income"),
    ("in_ghmc", "Inside GHMC (village values are city-wide averages)", "Village / town, Census 2011 and SECC", ("dummy", None), "?", "data artefact control"),
    ("z_res", "Residential zone", "Master plan 2031 zone (base: conservation / agriculture)", ("dummy", None), "+",
     "zoned for housing: permission is easy"),
    ("z_periurban", "Peri-urban zone", "Master plan 2031 zone (base: conservation / agriculture)", ("dummy", None), "+", "zoned for growth"),
    ("z_mixed", "Commercial / multiple-use zone", "Master plan 2031 zone (base: conservation / agriculture)", ("dummy", None), "+", "zoned for growth"),
    ("z_manuf", "Manufacturing zone", "Master plan 2031 zone (base: conservation / agriculture)", ("dummy", None), "+", "industrial estates are built out"),
    ("z_public", "Public / semi-public zone", "Master plan 2031 zone (base: conservation / agriculture)", ("dummy", None), "?", "institutions build slowly"),
    ("z_green", "Protected green / water / special", "Master plan 2031 zone (base: conservation / agriculture)", ("dummy", None), "-", "not for building"),
    ("z_go111", "GO 111 bio-conservation zone", "Master plan 2031 zone (base: conservation / agriculture)", ("dummy", None), "-", "not for building"),
    ("z_none", "Not covered by the 2031 sheets", "Master plan 2031 zone (base: conservation / agriculture)", ("dummy", None), "?", "coverage control"),
] + [(k, v, "District (base: Rangareddy)", ("dummy", None), "?", "design variable")
     for k, v in zip(C.DISTRICTS, ["Medak", "Nalgonda", "Mahabubnagar", "Hyderabad"])] + [
    ("p2020", "2020-2023 (vs 2017-2020)", "Period", ("dummy", None), "?", "design variable"),
]
LAB = {s[0]: s[1] for s in SPEC}; GRP = {s[0]: s[2] for s in SPEC}; UNIT = {s[0]: s[3] for s in SPEC}
EXP = {s[0]: s[4] for s in SPEC}; WHY = {s[0]: s[5] for s in SPEC}
PARENT = {"mix_above5": "lu_mix_1km", "tt_cbd_beyond": "ln_tt_cbd", "cbd_beyond20": "ln_d_cbd", "in_dense": "ln_d_urban",
          "built_pct2": "built_pct"}
TOTAL_EXP = {"mix_above5": "+", "tt_cbd_beyond": "-", "cbd_beyond20": "-"}     # expected sign of the slope beyond the knot

# accessibility block, set by the collinearity analysis (01_distances.py, README §2):
#  - straight-line CBD and ORR distance are replaced by network travel time (r 0.92-0.95 with it, so never both;
#    network fits better: best-subset BIC 60,310 vs 60,329 strict)
#  - airport, HITEC / FD and metro distance are not candidates: across all 64 subsets that contain each of them
#    their sign is a coin flip (negative in 47-56%) and almost never significant, i.e. what they carry cannot be
#    told apart from the CBD / ORR / dense-city distances. Metro is also a near-copy of CBD distance (r 0.88).
#  - dense city, CBD, ORR and major road keep their sign and significance in every subset: they stay.
NOT_CANDIDATE = {"ln_d_cbd", "cbd_beyond20", "ln_d_orr", "ln_d_jobs", "ln_d_metro", "ln_d_airport", "ln_tt_jobs"}
# the "near existing development" group (README §2.6):
#  - WorldPop is left out: r = 0.91 with night lights (WorldPop's own model uses night lights as an input), and in
#    the model it flips to a negative sign that nothing explains. Night lights stay (stronger, sensible sign).
#  - residential %, non-residential % and land-use mix (all computed from the same 1 km shares) flip sign against
#    each other; they are replaced by one built share within 1 km and its square (an inverted U with a peak).
NOT_CANDIDATE |= {"ln_wp", "res_pct", "nonres_pct", "lu_mix_1km", "mix_above5"}
#  - "inside the dense city" was only there to absorb the zeros of distance to the dense city (MODEL_REFINEMENT §3.4);
#    its cells are those whose 1 km window is >= 40% built, i.e. where the built-share square term already bends down
NOT_CANDIDATE |= {"in_dense"}
# explainability screen (README §4), applied after a first statistical selection that kept them: factors whose sign
# we cannot explain are not candidates. Dropping both costs BIC +63 and held-out AUC -0.0005 (strict); SC / ST share
# then falls below |t| 1.96 by itself. Put one back if a reason for its sign is found.
SCREENED = {"elev_100m": "negative on its own (-0.56, t -5.5), positive in the model (+0.24), not significant in 2017-20; "
                         "no mechanism we can name once slope, relief and drainage are in",
            "in_ghmc": "a control for census values being city-wide averages inside GHMC; with the census factors "
                       "eliminated it has no job left, and its sign flips (+1.54 alone, -0.20 in the model)"}
NOT_CANDIDATE |= set(SCREENED)
BEST_FIT_GROUP = ["res_pct", "nonres_pct", "lu_mix_1km", "mix_above5", "ln_wp"]   # shown as a comparison row


def odds(v, b, se):
    kind, k = UNIT[v]
    if kind == "half":
        f = -np.log(2); txt = "half as far"
    elif kind == "x2":
        f = np.log(2); txt = "twice as much"
    elif kind == "add":
        f = k; txt = f"+{k:g}"
    else:
        f = 1; txt = "yes vs no"
    return np.exp(f * b), np.exp(f * b - 1.96 * abs(f) * se), np.exp(f * b + 1.96 * abs(f) * se), txt


def main():
    d = C.load(RULE)
    cand = [s[0] for s in SPEC if s[0] not in NOT_CANDIDATE]
    miss = [c for c in cand if c not in d]
    if miss:
        log(f"not available, left out: {miss}"); cand = [c for c in cand if c in d]
    n0 = len(d); d = d.dropna(subset=cand).reset_index(drop=True)
    log(f"{RULE}: {len(d):,} of {n0:,} cells with every candidate, {int(d.change.sum()):,} changes, {len(cand)} candidates")

    # backward elimination; a hinge leaves with its parent. Then the automatic explainability screen: a weak factor
    # (|t| < 3.42, the BIC threshold at n = 120,000) whose sign is against both its expected sign and its own sign on
    # its own is a collinearity artefact (the professor's concern); it is removed and the selection rerun.
    def eliminate(cands):
        xs, steps = list(cands), []
        while True:
            r = C.fit(d, xs)
            t = r.tvalues.drop(["const"] + [f for f in C.FIXED if f in xs]).abs()
            if t.min() >= 1.96:
                return xs, steps, r
            v = t.idxmin(); drop = [v] + [h for h, p in PARENT.items() if p == v and h in xs]
            for x in drop:
                steps.append({"step": len(steps) + 1, "dropped": x, "label": LAB[x], "t": r.tvalues[x], "coef": r.params[x],
                              "note": "" if x == v else f"left with {LAB[v]}"})
                xs.remove(x)

    while True:
        xs, steps, r = eliminate(cand)
        bad = []
        for v in xs:
            if v in C.FIXED or EXP[v] == "?" or abs(r.tvalues[v]) >= 3.42 or v in PARENT.values() or v in PARENT:
                continue
            ra = C.fit(d, [v] + C.FIXED)
            if np.sign(r.params[v]) != (1 if EXP[v] == "+" else -1) and np.sign(ra.params[v]) != np.sign(r.params[v]):
                bad.append(v)
                SCREENED[v] = (f"auto: weak (t {r.tvalues[v]:+.2f}) and its sign ({r.params[v]:+.3f}) is against both the "
                               f"expected sign ({EXP[v]}) and its sign on its own ({ra.params[v]:+.3f})")
        if not bad:
            break
        log(f"screened out: {bad}")
        cand = [c for c in cand if c not in bad]
    final = xs
    dropped = [s["dropped"] for s in steps]
    rf = C.fit(d, cand)
    b = rf.params[dropped].values; V = rf.cov_params().loc[dropped, dropped].values
    wald = float(b @ np.linalg.pinv(V) @ b)
    log(f"final: {len([x for x in final if x not in C.FIXED])} factors; eliminated {len(dropped)}, Wald {wald:.1f}")

    # estimates pooled and per period
    sets = {"pooled": d, "2017-20": d[d.t0 == 2017], "2020-23": d[d.t0 == 2020]}
    est, fits = {}, []
    for nm, s in sets.items():
        xx = [x for x in final if not (nm != "pooled" and x in ("p2020",))]
        if nm == "2017-20":
            xx = [x for x in xx if x != "lag_chg_p2"]
        r = C.fit(s, xx); c = C.kz_const(s, r)
        if nm == "pooled":
            r_pooled = r
        e = pd.DataFrame({"est": r.params, "se": r.bse, "t": r.tvalues}); e.loc["const", ["est", "t"]] = [c, c / r.bse["const"]]
        est[nm] = e
        ll0 = sm.Logit(s.change.values, np.ones((len(s), 1))).fit(disp=0).llf
        auc, ll = C.cv_scores(s, xx)
        fits.append({"sample": nm, "cells": len(s), "changes": int(s.change.sum()), "parameters": len(xx) + 1,
                     "LL_constant": ll0, "LL_final": r.llf, "rho2": 1 - r.llf / ll0, "adj_rho2": 1 - (r.llf - len(xx) - 1) / ll0,
                     "AIC": r.aic, "BIC": r.bic, "AUC_cv": auc, "logloss_cv": ll})
    F = pd.DataFrame(fits)
    F.loc[0, "AUC_transfer_17to20"] = C.transfer_auc(d, final)
    # the current model (06_table18.py census, before the fixes) on the same cells, for comparison
    old = [v for v in pd.read_csv(C.ROOT / f"outputs/change/{'hmda' if RULE == 'strict' else 'hmda_persist'}/table18_census/table18.csv",
                                  index_col=0).index if v != "const"]
    d_old = d.copy(); d_old["ln_viirs"] = np.log1p(d_old.viirs_1km.clip(lower=0))     # as it was, with the bug
    ro = C.fit(d_old, old, robust=False); ao, lo = C.cv_scores(d_old, old)
    F = pd.concat([F, pd.DataFrame([{"sample": "pooled, current model (06 census)", "cells": len(d), "changes": int(d.change.sum()),
                                     "parameters": len(old) + 1, "LL_final": ro.llf, "AIC": ro.aic, "BIC": ro.bic, "AUC_cv": ao,
                                     "logloss_cv": lo, "AUC_transfer_17to20": C.transfer_auc(d_old, old)}])], ignore_index=True)
    # without the start-state control (dw_built), to show what it changes
    if "dw_built" in final:
        xn = [x for x in final if x != "dw_built"]; rn = C.fit(d, xn, robust=False); an, ln_ = C.cv_scores(d, xn)
        F = pd.concat([F, pd.DataFrame([{"sample": "pooled, final without the Dynamic World 'built' control", "cells": len(d),
                                         "changes": int(d.change.sum()), "parameters": len(xn) + 1, "LL_final": rn.llf, "AIC": rn.aic,
                                         "BIC": rn.bic, "AUC_cv": an, "logloss_cv": ln_}])], ignore_index=True)
        rN = C.fit(d, xn)
        without = {v: (rN.params[v], rN.tvalues[v]) for v in xn}
    else:
        without = {}
    # the price of explainability: the final model with the collinear near-development group put back
    xb = [x for x in final if x not in ("built_pct", "built_pct2")] + BEST_FIT_GROUP
    rb = C.fit(d, xb, robust=False); ab, lb = C.cv_scores(d, xb)
    F = pd.concat([F, pd.DataFrame([{"sample": "pooled, final with res %, non-res %, mix and WorldPop back in place of built %",
                                     "cells": len(d), "changes": int(d.change.sum()), "parameters": len(xb) + 1, "LL_final": rb.llf,
                                     "AIC": rb.aic, "BIC": rb.bic, "AUC_cv": ab, "logloss_cv": lb}])], ignore_index=True)

    # the table
    rows = []
    P, A, B = est["pooled"], est["2017-20"], est["2020-23"]
    vif = C.vif(d, [x for x in final if x not in C.FIXED])
    for v in ["const"] + [s[0] for s in SPEC if s[0] in final]:
        if v == "const":
            rows.append({"var": v, "group": "", "label": "Constant (corrected for the sample design)", "est": P.est[v], "t": P.t[v]})
            continue
        o, lo_, hi_, txt = odds(v, P.est[v], P.se[v])
        sA = A.est.get(v, np.nan); sB = B.est.get(v, np.nan)
        # the factor on its own (with the hinge partner if any, and the design variables only): a sign that differs
        # from the final model's means the other factors reverse it (confounding or collinearity), to be explained
        partner = [h for h, p in PARENT.items() if p == v and h in final]
        if v in PARENT and PARENT[v] in final:
            partner.append(PARENT[v])
        if v in C.FIXED:
            alone = (np.nan, np.nan)
        else:
            ra = C.fit(d, [v] + partner + C.FIXED); alone = (ra.params[v], ra.tvalues[v])
        same = (np.isnan(sA) or np.sign(sA) == np.sign(P.est[v])) and (np.isnan(sB) or np.sign(sB) == np.sign(P.est[v]))
        e = EXP[v]; sgn = "+" if P.est[v] > 0 else "-"
        rows.append({"var": v, "group": GRP[v], "label": LAB[v], "est": P.est[v], "t": P.t[v], "odds": o, "odds_lo": lo_, "odds_hi": hi_,
                     "odds_for": txt, "est_17_20": sA, "t_17_20": A.t.get(v, np.nan), "est_20_23": sB, "t_20_23": B.t.get(v, np.nan),
                     "same_sign_both_periods": same, "expected": e, "matches_expected": (e == "?") or (e == sgn),
                     "VIF": vif.get(v, np.nan), "strong_t_ge_3.42": abs(P.t[v]) >= 3.42,
                     "est_alone": alone[0], "t_alone": alone[1],
                     "same_sign_alone": np.isnan(alone[0]) or np.sign(alone[0]) == np.sign(P.est[v]),
                     "est_without_dw_built": without.get(v, (np.nan,))[0], "why_expected": WHY[v]})
        # inverted U of the built share: where it peaks and what it does to the odds at a few levels
        if v == "built_pct2" and "built_pct" in final:
            b1, b2 = P.est["built_pct"], P.est["built_pct2"]; peak = -b1 * 100 / (2 * b2)
            f_ = lambda x: np.exp(b1 * x + b2 * x * x / 100)
            per = lambda E: -E.est.get("built_pct", np.nan) * 100 / (2 * E.est.get("built_pct2", np.nan))
            rows.append({"var": "built_peak", "group": GRP[v], "est": peak, "t": np.nan, "odds": f_(peak), "odds_for": "peak vs 0%",
                         "label": f"  → together: odds vs fully open surroundings x{f_(20):.2f} at 20% built, x{f_(peak):.2f} at the "
                                  f"peak ({peak:.0f}%), x{f_(60):.2f} at 60%, x{f_(80):.2f} at 80% (estimate column: peak, %)",
                         "est_17_20": per(A), "est_20_23": per(B), "same_sign_both_periods": True, "expected": "+",
                         "matches_expected": True, "same_sign_alone": True, "why_expected": "edge of the built-up area"})
        # hinge: also the total slope beyond the knot (parent + hinge), which is what a reader wants to know
        if v in PARENT and PARENT[v] in final and v not in ("in_dense", "built_pct2"):
            p = PARENT[v]; Vc = r_pooled.cov_params()
            bt = P.est[p] + P.est[v]; st = float(np.sqrt(Vc.loc[p, p] + Vc.loc[v, v] + 2 * Vc.loc[p, v]))
            o, lo_, hi_, txt = odds(p, bt, st)
            tot = lambda E: E.est.get(p, np.nan) + E.est.get(v, np.nan)
            rows.append({"var": f"{v}_total", "group": GRP[v], "label": "  → total slope beyond the knot (sum of the two rows above)",
                         "est": bt, "t": bt / st, "odds": o, "odds_lo": lo_, "odds_hi": hi_, "odds_for": txt,
                         "est_17_20": tot(A), "est_20_23": tot(B), "same_sign_both_periods": np.sign(tot(A)) == np.sign(tot(B)),
                         "expected": TOTAL_EXP[v], "matches_expected": TOTAL_EXP[v] == ("+" if bt > 0 else "-"), "same_sign_alone": True,
                         "why_expected": WHY[v]})
    T = pd.DataFrame(rows); T.to_csv(OUT / "final_table.csv", index=False)
    pd.DataFrame(steps).to_csv(OUT / "elimination.csv", index=False); F.to_csv(OUT / "fit.csv", index=False)
    vif.rename("VIF").to_csv(OUT / "vif.csv")

    # markdown
    f = lambda x, n=3: "--" if pd.isna(x) else f"{x:.{n}f}"
    L = [f"# Final change model, {'strict' if RULE == 'strict' else 'persistence'} rule", "",
         "| Factor | Estimate | t | Odds ratio [95% CI] | for | 2017-20 est. (t) | 2020-23 est. (t) | alone est. (t) | expected | VIF |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    last = None
    for _, r in T.iterrows():
        if r.group and r.group != last:
            L.append(f"| ***{r.group}*** | | | | | | | | | |"); last = r.group
        if r["var"] == "const":
            L.append(f"| {r.label} | {f(r.est)} | {f(r.t, 2)} | | | | | | | |"); continue
        flag = "" if r.matches_expected else " ✗"
        flag += "" if r.same_sign_both_periods else " ↕"
        flag += "" if r.same_sign_alone else " ⇄"
        L.append(f"| {r.label} | {f(r.est)} | {f(r.t, 2)} | {r.odds:.2f}{'' if pd.isna(r.odds_lo) else f' [{r.odds_lo:.2f}, {r.odds_hi:.2f}]'} | {r.odds_for} | "
                 f"{f(r.est_17_20)} ({f(r.t_17_20, 1)}) | {f(r.est_20_23)} ({f(r.t_20_23, 1)}) | {f(r.est_alone)} ({f(r.t_alone, 1)}) | "
                 f"{r.expected}{flag} | {f(r.VIF, 1)} |")
    L += ["", "✗ sign differs from the expectation; ↕ sign differs between the two periods; ⇄ sign differs from the factor "
          "on its own (with district and period only), i.e. the other factors reverse it.", "",
          "| | cells | changes | parameters | rho2 | adj. rho2 | BIC | held-out AUC | held-out log-loss | AUC 2017-20 → 2020-23 |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for _, r in F.iterrows():
        L.append(f"| {r['sample']} | {r.cells:,.0f} | {r.changes:,.0f} | {r.parameters:.0f} | {f(r.get('rho2'))} | {f(r.get('adj_rho2'))} | "
                 f"{r.BIC:,.0f} | {r.AUC_cv:.4f} | {r.logloss_cv:.4f} | {f(r.get('AUC_transfer_17to20'), 4)} |")
    pd.DataFrame([{"factor": k, "label": LAB[k], "reason": v} for k, v in SCREENED.items()]).to_csv(OUT / "screened.csv", index=False)
    L += ["", "Removed by the explainability screen (not candidates):", "", "| factor | reason |", "|---|---|"]
    L += [f"| {LAB[k]} | {v} |" for k, v in SCREENED.items()]
    L += ["", f"Eliminated jointly: robust Wald χ² = {wald:.1f} on {len(dropped)} df, p = {chi2.sf(wald, len(dropped)):.2f}", "",
          "| step | eliminated | t when eliminated |", "|---|---|---|"]
    L += [f"| {s['step']} | {s['label']}{' (' + s['note'] + ')' if s['note'] else ''} | {s['t']:.2f} |" for s in steps]
    (OUT / "FINAL_TABLE.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
    plot(T)
    log("done")


def plot(T):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    INK, MUTED, GRID, SURF = "#0b0b0b", "#52514e", "#e1e0d9", "#fcfcfb"
    COL = "#111111"                                   # house style: charts in black and grey
    S = T[(T["var"] != "const") & ~T["var"].isin(C.FIXED + ["built_peak"])].reset_index(drop=True)
    n = len(S)
    fig, ax = plt.subplots(figsize=(8.6, 0.26 * n + 1.4), dpi=160)
    fig.patch.set_facecolor(SURF); ax.set_facecolor(SURF)
    y = np.arange(n)[::-1]
    ax.axvline(1, color="#c3c2b7", lw=1)
    ax.hlines(y, S.odds_lo, S.odds_hi, color="#8a8a8a", lw=1.6)
    ax.scatter(S.odds, y, s=22, color=COL, edgecolor=SURF, lw=1, zorder=3)
    bad = ~S.matches_expected.astype(bool).values
    ax.scatter(S.odds[bad], y[bad], s=60, facecolor="none", edgecolor=INK, lw=1, zorder=4)
    labels = [f"{l}  ({u})" for l, u in zip(S.label.str.replace(r", Census 2011 and SECC", "", regex=False), S.odds_for)]
    ax.set_yticks(y); ax.set_yticklabels(labels, fontsize=6.5, color=INK)
    ax.set_xscale("log")
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"x{v:g}"))
    ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    ax.set_xticks([0.2, 0.5, 1, 2, 5]); ax.tick_params(axis="x", labelsize=7, colors=MUTED)
    ax.grid(axis="x", color=GRID, lw=0.5); ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    # group separators
    g = S.group.values
    for i in range(1, n):
        if g[i] != g[i - 1]:
            ax.axhline(y[i] + 0.5, color=GRID, lw=0.8)
    ax.set_xlabel("odds ratio of development for the change in brackets, with 95% CI (cluster-robust by 4 km tile); "
                  "circled: sign not as expected", fontsize=7, color=MUTED, loc="left")
    fig.suptitle(f"Final change model ({'strict' if RULE == 'strict' else 'persistence'} rule): what each factor does to the "
                 "odds of open land being built on in 3 years", x=0.01, ha="left", fontsize=9, color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.97)); fig.savefig(OUT / "fig_odds.png", facecolor=SURF, bbox_inches="tight"); plt.close(fig)


if __name__ == "__main__":
    main()
