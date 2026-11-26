"""
Prof. Eluru's question (19 Nov): the model has several distance factors. If they are correlated, putting them
all in at once can distort each other's coefficients, and in a logit the distortion is exponential in the odds
(odds ratio = exp(beta)). Which distances are correlated, do they affect each other, and which set is best?

Distance factors (all ln km + 0.1, straight line, at t0):
  dense city (1 km window >= 40% built), old CBD, nearest ORR interchange, nearest major road, airport,
  HITEC City / Financial District, nearest open metro station
Plus Ethan's network travel times (ln minutes + 1, dated OSM roads) to the CBD, ORR and HITEC, and the
village-core proxy (nearest 2017 polling station), for the correlation and swap checks.

For each change rule (strict, persist):
  1. correlation matrix (Pearson on the model scale) and VIF, among the distances and with the other factors
  2. each distance alone vs all together, on top of the same non-distance controls
  3. pairwise: how much a's coefficient moves when b is added
  4. all 127 subsets of the 7 distances: BIC, held-out AUC / log-loss (5 folds of 4 km tiles), and how stable
     each distance's coefficient and sign are across every subset that contains it
  5. the same subsets with network times in place of straight-line CBD / ORR / HITEC distance

Usage:  OPENBLAS_NUM_THREADS=4 python experiments/final_model/01_distances.py   (about an hour; --figs redraws the
        figures from the saved CSVs in seconds)
Output: experiments/final_model/distances/  *.csv and fig_*.png
"""
import itertools, sys, time
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import common as C

OUT = C.HERE / "distances"; OUT.mkdir(exist_ok=True)
DIST = {"ln_d_urban": "Dense city", "ln_d_cbd": "Old CBD", "ln_d_orr": "ORR interchange",
        "ln_d_major_road": "Major road", "ln_d_airport": "Airport", "ln_d_jobs": "HITEC / FD", "ln_d_metro": "Metro station"}
NET = {"ln_tt_cbd": "Old CBD (network min)", "ln_tt_orr": "ORR (network min)", "ln_tt_jobs": "HITEC / FD (network min)"}
EXTRA = {"ln_d_lake": "Lake >= 2 ha", "ln_d_ps": "Village core (polling stn)", "ln_viirs": "Night lights (ln)",
         "built_pct": "Built within 1 km (%)"}
# non-distance controls, the same for every distance model (the factors of the final specification that are not
# distances, night lights on the corrected log scale, plus the dense-city dummy that absorbs the 10% of zeros)
BASE = ["trees_t0", "res_pct", "nonres_pct", "water_pct", "trees_pct", "lu_mix_1km", "ln_viirs", "ln_wp", "slope_deg",
        "relief_m", "ln_d_lake", "near_lake", "restricted", "large_pct_5km", "in_dense"] + C.FIXED
URBAN = {"ln_d_urban": "Dense city (half as far)", "ln_viirs": "Night lights (twice as bright)",
         "ln_wp": "WorldPop (twice the people)"}
URBAN_F = {"ln_d_urban": -np.log(2), "ln_viirs": np.log(2), "ln_wp": np.log(2)}     # odds multiplier exponent
T0 = time.time()
log = lambda s: print(f"[{time.time() - T0:6.0f}s] {s}", flush=True)
HALF = lambda b: 2.0 ** (-b)            # odds multiplier for "half as far" when the factor is ln km


def run(rule):
    d = C.load(rule); d["built_pct"] = d.res_pct + d.nonres_pct
    has_net = "ln_tt_cbd" in d
    cols = list(DIST) + (list(NET) if has_net else []) + list(EXTRA)
    d = d.dropna(subset=BASE + cols).reset_index(drop=True)
    log(f"{rule}: {len(d):,} cells, {int(d.change.sum()):,} changes, network times {'yes' if has_net else 'no'}")

    # 1. correlation and VIF
    R = d[cols].corr(); R.to_csv(OUT / f"corr_{rule}.csv")
    S = d[cols].corr(method="spearman"); S.to_csv(OUT / f"corr_spearman_{rule}.csv")
    v_block = C.vif(d, list(DIST)); v_full = C.vif(d, [b for b in BASE if b not in C.FIXED] + list(DIST))
    V = pd.DataFrame({"VIF among the 7 distances": v_block, "VIF in the full model": v_full[list(DIST)]})
    Xs = d[[b for b in BASE if b not in C.FIXED] + list(DIST)].astype(float); Xs = (Xs - Xs.mean()) / Xs.std()
    cond = float(np.sqrt(np.linalg.eigvalsh(np.corrcoef(Xs.values, rowvar=False)).max() /
                         np.linalg.eigvalsh(np.corrcoef(Xs.values, rowvar=False)).min()))
    V.to_csv(OUT / f"vif_{rule}.csv")

    # 2. alone vs together
    rows = []
    rall = C.fit(d, BASE + list(DIST))
    for v in DIST:
        r1 = C.fit(d, BASE + [v])
        rows.append({"factor": v, "label": DIST[v], "coef_alone": r1.params[v], "t_alone": r1.tvalues[v],
                     "coef_together": rall.params[v], "t_together": rall.tvalues[v],
                     "half_as_far_alone": HALF(r1.params[v]), "half_as_far_together": HALF(rall.params[v]),
                     "sign_flip": np.sign(r1.params[v]) != np.sign(rall.params[v])})
    A = pd.DataFrame(rows); A.to_csv(OUT / f"alone_vs_together_{rule}.csv", index=False)
    log(f"{rule}: alone vs together done")

    # 3. pairwise: % change in a's coefficient when b is added
    P = pd.DataFrame(index=list(DIST), columns=list(DIST), dtype=float)
    for a in DIST:
        ba = A.set_index("factor").coef_alone[a]
        for b in DIST:
            if a != b:
                P.loc[a, b] = 100 * (C.fit(d, BASE + [a, b], robust=False).params[a] - ba) / abs(ba)
    P.to_csv(OUT / f"pairwise_{rule}.csv")
    log(f"{rule}: pairwise done")

    # 4./5. all subsets
    out = []
    sets = {"straight": list(DIST)}
    if has_net:
        sets["network"] = ["ln_d_urban", "ln_tt_cbd", "ln_tt_orr", "ln_d_major_road", "ln_d_airport", "ln_tt_jobs", "ln_d_metro"]
    for fam, names in sets.items():
        for k in range(0, len(names) + 1):
            for S_ in itertools.combinations(names, k):
                xs = BASE + list(S_)
                r = C.fit(d, xs, robust=False)
                auc, ll = C.cv_scores(d, xs)
                row = {"family": fam, "subset": "+".join(S_) or "(none)", "k": k, "LL": r.llf, "BIC": r.bic,
                       "AUC_cv": auc, "logloss_cv": ll}
                if k:
                    rr = C.fit(d, xs)          # robust t for the sign/stability summary
                    for v in S_:
                        row[f"b_{v}"] = rr.params[v]; row[f"t_{v}"] = rr.tvalues[v]
                out.append(row)
            log(f"{rule} {fam}: subsets of size {k} done")
    Sub = pd.DataFrame(out); Sub.to_csv(OUT / f"subsets_{rule}.csv", index=False)
    pd.Series({"condition_number_full_design": cond, "cells": len(d), "changes": int(d.change.sum())}).to_csv(OUT / f"meta_{rule}.csv")

    # 6. the same question for the "urban intensity" group, which correlates as strongly as the distances do:
    #    distance to the dense city, night lights, WorldPop. Controls: BASE without them + four non-urban distances
    ctrl = [b for b in BASE if b not in URBAN] + ["ln_d_cbd", "ln_d_orr", "ln_d_major_road", "ln_d_airport"]
    rows = []
    for k in range(0, len(URBAN) + 1):
        for S_ in itertools.combinations(URBAN, k):
            r = C.fit(d, ctrl + list(S_)); auc, ll = C.cv_scores(d, ctrl + list(S_))
            row = {"subset": "+".join(S_) or "(none)", "k": k, "BIC": C.fit(d, ctrl + list(S_), robust=False).bic,
                   "AUC_cv": auc, "logloss_cv": ll}
            for v in S_:
                row[f"b_{v}"] = r.params[v]; row[f"t_{v}"] = r.tvalues[v]
            rows.append(row)
    U = pd.DataFrame(rows); U.to_csv(OUT / f"urban_subsets_{rule}.csv", index=False)
    log(f"{rule}: urban-intensity subsets done")
    return d, R, V, A, P, Sub, cond, U


def figures(res):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap
    INK, MUTED, GRID, SURF = "#0b0b0b", "#52514e", "#e1e0d9", "#fcfcfb"
    BLUE, ORANGE = "#111111", "#111111"          # house style: charts in black and grey
    div = LinearSegmentedColormap.from_list("div", ["#184f95", "#6da7ec", "#f0efec", "#ec8a89", "#b52b2a"])
    plt.rcParams.update({"font.size": 8, "axes.edgecolor": "#c3c2b7", "axes.labelcolor": INK, "xtick.color": MUTED,
                         "ytick.color": MUTED, "figure.facecolor": SURF, "axes.facecolor": SURF, "savefig.facecolor": SURF})

    # correlation heatmap (strict sample; the persistence sample is almost identical)
    _, R, *_ = res["strict"]
    lab = {**DIST, **NET, **EXTRA}
    n = len(R); fig, ax = plt.subplots(figsize=(0.55 * n + 2.2, 0.5 * n + 1.2), dpi=160)
    M = R.values.copy(); M[np.triu_indices(n, 0)] = np.nan          # lower triangle only, no diagonal
    ax.imshow(np.abs(M), cmap="Greys", vmin=0, vmax=1.15)      # shade = strength; the number shows the sign
    for i in range(n):
        for j in range(i + 1):
            if i != j:
                ax.text(j, i, f"{R.values[i, j]:.2f}", ha="center", va="center", fontsize=6.5,
                        color="#ffffff" if abs(R.values[i, j]) > 0.55 else INK)
    ax.set_xticks(range(n)); ax.set_xticklabels([lab[c] for c in R.columns], rotation=55, ha="right")
    ax.set_yticks(range(n)); ax.set_yticklabels([lab[c] for c in R.index])
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(length=0)
    ax.set_title("How strongly the distance factors move together (Pearson r on the model scale, strict-rule sample; darker = stronger)", loc="left", fontsize=9, color=INK)
    fig.tight_layout(); fig.savefig(OUT / "fig_corr.png"); plt.close(fig)

    # alone vs together: odds multiplier for "half as far", both rules
    fig, axs = plt.subplots(1, 2, figsize=(9, 3.6), dpi=160, sharey=True)
    for ax, rule, col in zip(axs, ("strict", "persist"), (BLUE, ORANGE)):
        A = res[rule][3].iloc[::-1].reset_index(drop=True)
        y = np.arange(len(A))
        ax.axvline(1, color="#c3c2b7", lw=1)
        for i, a in A.iterrows():
            ax.annotate("", xy=(a.half_as_far_together, i), xytext=(a.half_as_far_alone, i),
                        arrowprops=dict(arrowstyle="-|>", color=col, lw=1.4, shrinkA=4, shrinkB=4))
        ax.scatter(A.half_as_far_alone, y, s=40, facecolor=SURF, edgecolor=col, lw=1.5, zorder=3, label="alone")
        ax.scatter(A.half_as_far_together, y, s=40, color=col, edgecolor=SURF, lw=1.5, zorder=3, label="all 7 together")
        ax.set_xscale("log"); ax.set_yticks(y); ax.set_yticklabels(A.label)
        ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"x{v:g}"))
        ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
        ax.set_xticks([0.5, 0.7, 1, 1.4, 2, 3]); ax.grid(axis="x", color=GRID, lw=0.5); ax.set_axisbelow(True)
        for s in ("top", "right", "left"):
            ax.spines[s].set_visible(False)
        ax.set_title(f"{'Strict' if rule == 'strict' else 'Persistence'} rule", loc="left", fontsize=9, color=INK)
        ax.set_xlabel("odds when half as far (>1: closer = more building)")
        ax.legend(frameon=False, loc="lower right", fontsize=7)
    fig.suptitle("Each distance alone (hollow) vs all seven together (filled), same controls", x=0.01, ha="left",
                 fontsize=10, color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.93)); fig.savefig(OUT / "fig_alone_vs_together.png"); plt.close(fig)

    # stability across all subsets: coefficient of each distance in every subset that contains it
    fig, axs = plt.subplots(1, 2, figsize=(9, 3.6), dpi=160, sharey=True)
    for ax, rule, col in zip(axs, ("strict", "persist"), (BLUE, ORANGE)):
        Sub = res[rule][5]; Sub = Sub[Sub.family == "straight"]
        names = list(DIST)[::-1]
        ax.axvline(1, color="#c3c2b7", lw=1)
        rng = np.random.default_rng(0)
        for i, v in enumerate(names):
            b = Sub[f"b_{v}"].dropna().values; t = Sub[f"t_{v}"].dropna().values
            sig = np.abs(t) >= 1.96
            jit = rng.uniform(-0.18, 0.18, len(b))
            ax.scatter(HALF(b[sig]), i + jit[sig], s=9, color=col, alpha=0.8, lw=0)
            ax.scatter(HALF(b[~sig]), i + jit[~sig], s=9, facecolor="none", edgecolor="#898781", lw=0.6)
        ax.set_xscale("log"); ax.set_yticks(range(len(names))); ax.set_yticklabels([DIST[v] for v in names])
        ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"x{v:g}"))
        ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
        ax.set_xticks([0.5, 0.7, 1, 1.4, 2, 3]); ax.grid(axis="x", color=GRID, lw=0.5); ax.set_axisbelow(True)
        for s in ("top", "right", "left"):
            ax.spines[s].set_visible(False)
        ax.set_title(f"{'Strict' if rule == 'strict' else 'Persistence'} rule", loc="left", fontsize=9, color=INK)
        ax.set_xlabel("odds when half as far, in each of the 64 subsets with it")
    fig.suptitle("Does a distance keep its effect whatever other distances are in the model? "
                 "(filled: |t| >= 1.96; hollow grey: not significant)", x=0.01, ha="left", fontsize=9, color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.93)); fig.savefig(OUT / "fig_subsets.png"); plt.close(fig)

    # pairwise: % change of a's coefficient when b is added
    fig, axs = plt.subplots(1, 2, figsize=(9.5, 3.9), dpi=160)
    for ax, rule in zip(axs, ("strict", "persist")):
        P = res[rule][4].astype(float); n = len(P)
        ax.imshow(np.clip(np.abs(P.values), 0, 150), cmap="Greys", vmin=0, vmax=170)
        for i in range(n):
            for j in range(n):
                if i != j:
                    v = P.values[i, j]
                    ax.text(j, i, f"{v:+.0f}", ha="center", va="center", fontsize=6.5,
                            color="#ffffff" if abs(v) > 75 else INK)
        ax.set_xticks(range(n)); ax.set_xticklabels([DIST[c] for c in P.columns], rotation=55, ha="right")
        ax.set_yticks(range(n)); ax.set_yticklabels([DIST[c] for c in P.index] if rule == "strict" else [])
        ax.tick_params(length=0)
        for s in ax.spines.values():
            s.set_visible(False)
        ax.set_title(f"{'Strict' if rule == 'strict' else 'Persistence'} rule", loc="left", fontsize=9, color=INK)
    fig.suptitle("% change in the row factor's coefficient when the column factor is added (-100 = wiped out; "
                 "beyond -100 = sign flips)", x=0.01, ha="left", fontsize=9, color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.92)); fig.savefig(OUT / "fig_pairwise.png"); plt.close(fig)

    # urban-intensity group: each alone vs all three together
    fig, axs = plt.subplots(1, 2, figsize=(9, 2.3), dpi=160, sharey=True)
    for ax, rule, col in zip(axs, ("strict", "persist"), (BLUE, ORANGE)):
        U = res[rule][7]; names = list(URBAN)[::-1]
        ax.axvline(1, color="#c3c2b7", lw=1)
        for i, v in enumerate(names):
            a = np.exp(URBAN_F[v] * U.loc[U.subset == v, f"b_{v}"].iloc[0])
            t = np.exp(URBAN_F[v] * U.loc[U.k == len(URBAN), f"b_{v}"].iloc[0])
            ax.annotate("", xy=(t, i), xytext=(a, i), arrowprops=dict(arrowstyle="-|>", color=col, lw=1.4, shrinkA=4, shrinkB=4))
            ax.scatter([a], [i], s=40, facecolor=SURF, edgecolor=col, lw=1.5, zorder=3, label="alone" if i == 0 else None)
            ax.scatter([t], [i], s=40, color=col, edgecolor=SURF, lw=1.5, zorder=3, label="all three together" if i == 0 else None)
        ax.set_xscale("log"); ax.set_yticks(range(len(names))); ax.set_yticklabels([URBAN[v] for v in names])
        ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"x{v:g}"))
        ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
        ax.set_xticks([0.5, 0.7, 1, 1.4, 2, 3]); ax.grid(axis="x", color=GRID, lw=0.5); ax.set_axisbelow(True)
        for s in ("top", "right", "left"):
            ax.spines[s].set_visible(False)
        ax.set_title(f"{'Strict' if rule == 'strict' else 'Persistence'} rule", loc="left", fontsize=9, color=INK)
        ax.set_xlabel("odds of development (>1: more building)")
        ax.legend(frameon=False, loc="upper right", fontsize=7)
    fig.suptitle("The urban-intensity group: each alone (hollow) vs all three together (filled)", x=0.01, ha="left",
                 fontsize=10, color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.88)); fig.savefig(OUT / "fig_urban.png"); plt.close(fig)


def from_csv(rule):
    """the results of run(rule) read back from its CSVs, to redraw the figures without refitting (--figs)"""
    A = pd.read_csv(OUT / f"alone_vs_together_{rule}.csv")
    return (None, pd.read_csv(OUT / f"corr_{rule}.csv", index_col=0), pd.read_csv(OUT / f"vif_{rule}.csv", index_col=0), A,
            pd.read_csv(OUT / f"pairwise_{rule}.csv", index_col=0), pd.read_csv(OUT / f"subsets_{rule}.csv"), None,
            pd.read_csv(OUT / f"urban_subsets_{rule}.csv"))


if __name__ == "__main__":
    if "--figs" in sys.argv:
        figures({rule: from_csv(rule) for rule in ("strict", "persist")}); sys.exit()
    res = {rule: run(rule) for rule in ("strict", "persist")}
    figures(res)
    log("done")
