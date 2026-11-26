"""
Map figure for the final model: where the model expects open land to be built on, next to where it was.

Both panels use the sampled cells of one rule, put back to population scale with the sampling weights w
(changes are over-sampled), and averaged over ~3 km hexagons:
  left:  predicted probability of change in 3 years (final pooled model, King-Zeng constant)
  right: observed share of open land that changed in 3 years
Same colour scale on both, so a hexagon that is darker on the right than on the left is development the
model did not expect.

Usage:  python experiments/final_model/03_maps.py [strict|persist]
Output: experiments/final_model/<rule>/fig_map.png
"""
import sys
from pathlib import Path
import numpy as np, pandas as pd, geopandas as gpd
sys.path.insert(0, str(Path(__file__).parent))
import common as C

RULE = sys.argv[1] if len(sys.argv) > 1 else "strict"
OUT = C.HERE / RULE


def main():
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap, LogNorm
    T = pd.read_csv(OUT / "final_table.csv")
    T = T[~T["var"].str.endswith("_total") & (T["var"] != "built_peak")].set_index("var").est   # derived rows are not coefficients
    d = C.load(RULE)
    xs = [v for v in T.index if v != "const"]
    d = d.dropna(subset=xs).reset_index(drop=True)
    d["p"] = 1 / (1 + np.exp(-(T["const"] + d[xs].astype(float).values @ T[xs].values)))
    INK, MUTED, SURF = "#0b0b0b", "#52514e", "#fcfcfb"
    seq = LinearSegmentedColormap.from_list("seq", ["#f2f2f2", "#c8c8c8", "#8c8c8c", "#4d4d4d", "#111111"])   # grey scale
    hmda = gpd.read_file(C.ROOT / "data/raw/hmda_boundary_wgs84.geojson").to_crs(32644)
    orr = gpd.read_file(C.ROOT / "data/processed/lu/prox/orr_access.gpkg").to_crs(32644)
    ext = (d.x.min(), d.x.max(), d.y.min(), d.y.max()); G = 40
    fig, axs = plt.subplots(1, 2, figsize=(10, 5.4), dpi=160)
    fig.patch.set_facecolor(SURF)
    rates = {}
    for ax, (val, title) in zip(axs, ((d.p, "Predicted by the final model"), (d.change.astype(float), "Observed"))):
        ax.set_facecolor(SURF)
        # population-scale mean per hexagon = sum(w * value) / sum(w); same grid and extent, so the hexagons line up
        hw = ax.hexbin(d.x, d.y, C=d.w, gridsize=G, extent=ext, reduce_C_function=np.sum, mincnt=8)
        W = hw.get_array().copy(); hw.remove()
        hb = ax.hexbin(d.x, d.y, C=val * d.w * 100, gridsize=G, extent=ext, reduce_C_function=np.sum, mincnt=8,
                       cmap=seq, linewidths=0.25, edgecolors=SURF)
        rates[title] = hb.get_array() / W
        hb.set_array(np.clip(rates[title], 0.05, None))
        hmda.boundary.plot(ax=ax, color="#898781", lw=0.6)
        ax.scatter(orr.geometry.x, orr.geometry.y, s=9, facecolor="#ffffff", edgecolor=INK, lw=0.6, zorder=4)
        ax.set_title(title, loc="left", fontsize=9, color=INK); ax.set_axis_off(); ax.set_aspect("equal")
    hi = max(2.0, float(np.nanpercentile(rates["Observed"], 98)))
    for ax in axs:
        ax.collections[0].set_norm(LogNorm(vmin=0.05, vmax=hi))
    cb = fig.colorbar(axs[1].collections[0], ax=axs, orientation="horizontal", fraction=0.04, pad=0.02, aspect=50)
    cb.set_label("% of open land built on in 3 years (population scale, ~3 km hexagons; white dots: ORR interchanges)",
                 fontsize=8, color=MUTED)
    cb.ax.tick_params(labelsize=7, colors=MUTED); cb.outline.set_edgecolor("#c3c2b7")
    cb.set_ticks([t for t in (0.05, 0.1, 0.2, 0.5, 1, 2, 5, 10) if t <= hi])
    cb.ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}%"))
    cb.ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    r = np.corrcoef(np.log(np.clip(rates["Predicted by the final model"], 0.01, None)),
                    np.log(np.clip(rates["Observed"], 0.01, None)))[0, 1]
    fig.suptitle(f"Where open land gets built on, 2017-2023 ({'strict' if RULE == 'strict' else 'persistence'} rule): "
                 f"model vs observed (hexagon correlation of log rates r = {r:.2f}, in-sample)", x=0.01, ha="left",
                 fontsize=10, color=INK)
    fig.savefig(OUT / "fig_map.png", facecolor=SURF, bbox_inches="tight"); plt.close(fig)
    print("written", OUT / "fig_map.png", "hexagon r", round(r, 3))


if __name__ == "__main__":
    main()
