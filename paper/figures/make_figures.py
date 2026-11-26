"""
Figures for paper/PAPER_DRAFT.md. Run from the repository root:

    python paper/figures/make_figures.py

Every number below is copied from a repository file, named next to it. The map figure reads
outputs/lu20/maps_final/landuse_2023_20m.tif and data/processed/aoi_utm44n.gpkg.

Colours follow the dataviz reference palette. Node.js is not installed here, so the palettes were
checked with a Python port of the skill's validate_palette.js (same thresholds):
  - bar charts: series blue #2a78d6 / orange #eb6834 (adjacent pairs, light): all checks pass;
  - land-use map: #eda100 res, #d6336c non-res, #2a78d6 water, #1e7a3c trees (all pairs, light): all
    checks pass except contrast of #eda100 (2.1:1, relief: the legend names every class);
    #e5e1c9 open is the recessive matrix colour, at least 18 OKLab dE from every class colour
    (normal and protan/deutan vision).
Static print figures, light mode only.
"""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Patch

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent

# -- chrome (dataviz reference palette, light) --------------------------------------------------
SURF, INK, INK2, MUTED, GRID, AXIS = "#ffffff", "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#c3c2b7"
BLUE, ORANGE = "#111111", "#6e6e6e"          # house style: charts in black and grey
GRAY_DARK, GRAY_LIGHT = "#898781", "#c3c2b7"
LU = {1: "#eda100", 2: "#d6336c", 3: "#2a78d6", 4: "#1e7a3c", 5: "#e5e1c9"}
LU_NAME = {1: "Residential", 2: "Non-residential built", 3: "Water", 4: "Trees / forest", 5: "Other open"}

plt.rcParams.update({
    "font.family": ["Segoe UI", "Arial", "DejaVu Sans"], "font.size": 9,
    "axes.edgecolor": AXIS, "axes.labelcolor": INK2, "xtick.color": MUTED, "ytick.color": MUTED,
    "text.color": INK, "figure.facecolor": SURF, "axes.facecolor": SURF, "savefig.facecolor": SURF,
    "axes.spines.top": False, "axes.spines.right": False,
})


def px_per_unit(ax):
    """Display pixels per data unit along x and y (call after the layout is final)."""
    ax.figure.canvas.draw()
    (x0, y0), (x1, y1) = ax.transData.transform([(0, 0), (1, 1)])
    return abs(x1 - x0), abs(y1 - y0)


def rounded_bar(ax, centre, value, thick, color, horizontal, rpx=4, zorder=2):
    """One polygon: square at the baseline (0), corners of radius rpx pixels at the data end."""
    from matplotlib.patches import Polygon
    sx, sy = px_per_unit(ax)
    ra = (rpx / sx) if horizontal else (rpx / sy)          # radius along the bar, data units
    rc = (rpx / sy) if horizontal else (rpx / sx)          # radius across the bar, data units
    ra, rc = min(ra, value / 2), min(rc, thick / 2)
    lo, hi = centre - thick / 2, centre + thick / 2
    t1 = np.linspace(-np.pi / 2, 0, 10); t2 = np.linspace(0, np.pi / 2, 10)
    pts = [(0, lo), (value - ra, lo)]
    pts += [(value - ra + ra * np.cos(t), lo + rc + rc * np.sin(t)) for t in t1]
    pts += [(value - ra + ra * np.cos(t), hi - rc + rc * np.sin(t)) for t in t2]
    pts += [(value - ra, hi), (0, hi)]
    if not horizontal:
        pts = [(b, a) for a, b in pts]
    ax.add_patch(Polygon(pts, closed=True, facecolor=color, edgecolor="none", linewidth=0, zorder=zorder))


# ------------------------------------------------------------------------------------------------
# Figure: macro-F1 of our maps and existing products on the same hand-labelled points
# ------------------------------------------------------------------------------------------------
def fig_products():
    # (label, macro-F1, lo, hi, kind)  kind: ours | full | partial
    five = [
        # final 20 m maps: outputs/lu20/maps_final/check_scores.csv (n = 312)
        ("Ours, final 20 m maps (2023)", 0.649, 0.583, 0.719, "ours"),
        # first 10 m model and products: outputs/lu/handlabel_eval.csv, subset conf<=2 (n = 313)
        ("Ours, first 10 m model (Sep)", 0.617, 0.548, 0.693, "ours"),
        # SIS-DP: outputs/lu/handlabel_eval_sisdp.csv (n = 312)
        ("NRSC SIS-DP 1:10K (2016-19)", 0.517, 0.447, 0.598, "full"),
        ("Dynamic World 2023", 0.384, 0.329, 0.445, "full"),
        ("SenCLIP zero-shot (89% coverage)", 0.34502, 0.287, 0.410, "full"),
        ("ESA WorldCover 2021", 0.337, 0.282, 0.408, "full"),
        ("GHS-BUILT-C 2018", 0.301, 0.260, 0.344, "full"),
        ("BigEarthNet v2 ResNet-50", 0.280, 0.237, 0.330, "full"),
        ("WRI intra-urban 2020 (29%)", 0.454, 0.362, 0.497, "partial"),
        ("EULUC-Globe 2024 (22%)", 0.3646, 0.094, 0.443, "partial"),
        ("GULU / PPUL-Net 2020 (19%)", 0.296, 0.093, 0.378, "partial"),
        ("Global Industrial Land 2023 (41%)", 0.190, 0.138, 0.241, "partial"),
    ]
    # 4-class: outputs/lu20/external/handlabels_products.csv (October 20 m year_2023 model, n = 313)
    four = [
        ("Ours, 20 m (Oct production model)", 0.673, 0.599, 0.753, "ours"),
        ("ESA WorldCover 2021", 0.619, 0.544, 0.706, "full"),
        ("Dynamic World 2023", 0.614, 0.542, 0.698, "full"),
        ("Esri / Impact Observatory 2023", 0.556, 0.483, 0.632, "full"),
    ]
    col = {"ours": BLUE, "full": GRAY_DARK, "partial": GRAY_LIGHT}
    fig, axes = plt.subplots(2, 1, figsize=(7.0, 6.6), gridspec_kw={"height_ratios": [len(five) + 1.6, len(four) + 0.6]})
    todo = []
    for ax, rows, title in [
        (axes[0], five, "(a) Five land-use classes, stratum-weighted macro-F1 on the hand-labelled points"),
        (axes[1], four, "(b) Four land-cover classes (built, water, trees, open), same points"),
    ]:
        ys = []
        y = 0.0
        for i, (lab, v, lo, hi, kind) in enumerate(rows):
            if kind == "partial" and rows[i - 1][4] != "partial":
                y += 0.6
                ax.text(0.0, y - 0.05, "Scored only where the product has data (not comparable with the bars above)",
                        ha="left", va="center", fontsize=7.5, color=MUTED, style="italic")
                y += 0.55
            ys.append(y)
            todo.append((ax, y, v, col[kind]))
            ax.plot([lo, hi], [y, y], color=INK2, lw=1, solid_capstyle="butt", zorder=3)
            ax.text(max(hi, v) + 0.012, y, f"{v:.2f}", va="center", ha="left", fontsize=8.5, color=INK)
            y += 1.0
        ax.set_yticks(ys)
        ax.set_yticklabels([r[0] for r in rows], fontsize=8.5, color=INK2)
        ax.tick_params(axis="y", length=0)
        ax.set_ylim(y - 0.4, -0.7)
        ax.set_xlim(0, 0.85)
        ax.set_xticks(np.arange(0, 0.81, 0.2))
        ax.xaxis.grid(True, color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        ax.spines["left"].set_visible(False)
        ax.set_title(title, loc="left", fontsize=9, color=INK, pad=6)
        ax.set_xlabel("macro-F1 (thin line: 95% stratified bootstrap interval)", fontsize=8, color=MUTED)
    fig.tight_layout(h_pad=1.6)
    for ax, y, v, c in todo:                     # bars after the layout, so the 4 px corners are true pixels
        rounded_bar(ax, y, v, 0.56, c, horizontal=True)
    fig.savefig(OUT / "fig_product_comparison.png", dpi=200)
    plt.close(fig)


# ------------------------------------------------------------------------------------------------
# Figure: per-class F1, first 10 m model vs final 20 m maps
# ------------------------------------------------------------------------------------------------
def fig_per_class():
    classes = ["Residential", "Non-residential\nbuilt", "Water", "Trees /\nforest", "Other open"]
    sep10 = [0.671, 0.408, 0.715, 0.460, 0.829]     # outputs/lu/handlabel_eval.csv, ours [ALL], conf<=2
    final = [0.774, 0.503, 0.701, 0.422, 0.847]     # outputs/lu20/maps_final/check_scores.csv
    fig, ax = plt.subplots(figsize=(6.4, 3.3))
    x = np.arange(len(classes)); w = 0.22; gap = 0.012          # about 24 px bars with a 2 px surface gap
    for i in range(len(classes)):
        ax.text(x[i] + w / 2 + gap / 2, final[i] + 0.02, f"{final[i]:.2f}", ha="center", va="bottom", fontsize=8, color=INK)
    ax.set_xticks(x); ax.set_xticklabels(classes, fontsize=8.5, color=INK2)
    ax.tick_params(axis="x", length=0)
    ax.set_ylim(0, 1.0); ax.set_yticks(np.arange(0, 1.01, 0.2))
    ax.yaxis.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)
    ax.set_ylabel("F1 on hand-labelled points", fontsize=8.5)
    ax.set_xlim(-0.6, len(classes) - 0.4)
    ax.legend(handles=[Patch(color=ORANGE, label="First 10 m model, 181 features (Sep 2026)"),
                       Patch(color=BLUE, label="Final 20 m maps, cw_prior, 5 seeds (Nov 2026)")],
              loc="upper left", fontsize=8, frameon=False, ncol=1, labelcolor=INK2)
    fig.tight_layout()
    for i in range(len(classes)):
        rounded_bar(ax, x[i] - w / 2 - gap / 2, sep10[i], w, ORANGE, horizontal=False)
        rounded_bar(ax, x[i] + w / 2 + gap / 2, final[i], w, BLUE, horizontal=False)
    fig.savefig(OUT / "fig_per_class_f1.png", dpi=200)
    plt.close(fig)


# ------------------------------------------------------------------------------------------------
# Figure: final 20 m land-use map, 2023
# ------------------------------------------------------------------------------------------------
def fig_map():
    import rasterio, geopandas as gpd
    from matplotlib.colors import ListedColormap
    from pyproj import Transformer
    with rasterio.open(ROOT / "outputs/lu20/maps_final/landuse_2023_20m.tif") as s:
        cls = s.read(1); b = s.bounds
    # 2 x 2 block mode for display only (5600 x 5400 cells -> 2800 x 2700)
    h, w = (cls.shape[0] // 2) * 2, (cls.shape[1] // 2) * 2
    blocks = cls[:h, :w].reshape(h // 2, 2, w // 2, 2).transpose(0, 2, 1, 3).reshape(h // 2, w // 2, 4)
    counts = np.stack([(blocks == c).sum(-1) for c in range(6)], -1)
    disp = counts.argmax(-1).astype(np.uint8)
    cmap = ListedColormap([SURF] + [LU[c] for c in range(1, 6)])
    fig, ax = plt.subplots(figsize=(7.0, 7.4))
    ext = (b.left / 1000, b.left / 1000 + w * 0.02, b.top / 1000 - h * 0.02, b.top / 1000)
    ax.imshow(disp, cmap=cmap, vmin=0, vmax=5, interpolation="nearest", extent=ext)
    aoi = gpd.read_file(ROOT / "data/processed/aoi_utm44n.gpkg").to_crs(32644)
    from shapely.affinity import scale as shp_scale
    aoi.boundary.apply(lambda g: shp_scale(g, 1 / 1000, 1 / 1000, origin=(0, 0))).plot(ax=ax, color=INK2, linewidth=0.6)
    # orientation points: Charminar (DATA.md, about 231000, 1921000) and Gachibowli (common20.WINDOWS)
    gx, gy = Transformer.from_crs(4326, 32644, always_xy=True).transform(78.3410, 17.4180)
    for (px, py, lab, dx) in [(231.0, 1921.0, "Charminar (old city)", 2.5), (gx / 1000, gy / 1000, "Gachibowli", -2.5)]:
        ax.plot(px, py, "o", ms=5, mfc=INK, mec=SURF, mew=1.5, zorder=5)
        ax.text(px + dx, py + 1.2, lab, fontsize=8, color=INK, ha="left" if dx > 0 else "right", zorder=5,
                bbox=dict(boxstyle="round,pad=0.2", fc=SURF, ec="none", alpha=0.85))
    # scale bar, 20 km, in the empty upper-left corner
    x0, y0 = b.left / 1000 + 2, b.top / 1000 - 5
    ax.add_patch(Rectangle((x0, y0), 20, 0.9, color=INK, lw=0))
    ax.text(x0 + 10, y0 + 2.0, "20 km", ha="center", fontsize=8, color=INK2)
    # legend with class shares of HMDA in 2023 (outputs/lu20/maps_final/CHECK.md)
    share = {1: 9.4, 2: 7.2, 3: 3.0, 4: 11.8, 5: 68.7}
    ax.legend(handles=[Patch(facecolor=LU[c], edgecolor=AXIS if c == 5 else LU[c], lw=0.5,
                             label=f"{LU_NAME[c]}  {share[c]:.1f}%") for c in range(1, 6)],
              loc="upper right", bbox_to_anchor=(1.02, 1.04), fontsize=8.5, frameon=True, facecolor=SURF, edgecolor="none", labelcolor=INK2,
              title="Share of HMDA, 2023", title_fontsize=8.5)
    ax.set_xlim(ext[0], ext[1]); ax.set_ylim(ext[2], ext[3])
    ax.set_aspect("equal"); ax.axis("off")
    fig.tight_layout()
    fig.savefig(OUT / "fig_landuse_2023_20m.png", dpi=200)
    plt.close(fig)


# ------------------------------------------------------------------------------------------------
# Figure: pipeline flow diagram
# ------------------------------------------------------------------------------------------------
def fig_pipeline():
    fig, ax = plt.subplots(figsize=(7.2, 5.4))
    ax.set_xlim(0, 100); ax.set_ylim(0, 76); ax.axis("off")

    def box(x, y, w, h, title, body, fc="#f4f3ef", ec=AXIS, tc=INK):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1.2", fc=fc, ec=ec, lw=0.8))
        ax.text(x + 1.6, y + h - 1.8, title, fontsize=8.5, fontweight="bold", color=tc, va="top")
        ax.text(x + 1.6, y + h - 5.2, body, fontsize=7.4, color=INK2, va="top", linespacing=1.35)

    def arrow(x1, y1, x2, y2):
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=1.0, shrinkA=0, shrinkB=0, mutation_scale=9))

    # inputs (left) and labels (right)
    box(2, 55, 44, 19, "Inputs, one set per year (Earth Engine)",
        "Sentinel-2 L2A annual median, Cloud Score+ mask\n(B2 B3 B4 B5 B8 B11 B12)\n"
        "Open Buildings 2.5D Temporal: cover, height,\nmax height, count\nVIIRS annual night lights")
    box(54, 55, 44, 19, "Training labels, one set per year",
        "OSM as mapped on 31 Dec (Geofabrik snapshots):\nresidential, then non-residential painted last\n"
        "Water: JRC, WorldCover, Dynamic World agree\nTrees / open: OSM, or WorldCover and\nDynamic World agree")
    box(2, 33, 44, 17, "20 m grid and 53 features",
        "10 m tiles (4 km) block-averaged to 20 m\nSpectral indices (NDVI, NDBI, MNDWI, BSI)\n"
        "Neighbourhood means over 60 / 140 / 300 / 620 m\nBuilding size, height, texture")
    box(54, 33, 44, 17, "Training cells",
        "Cell >= 50% labelled; majority class\nUp to 100 cells per class per 4 km tile\n"
        "None within 400 m of a hand-labelled point\n146k (2017) to 189k (2023) cells")
    box(18, 13, 64, 15, "LightGBM, one model per year x 5 seeds",
        "400 trees, learning rate 0.05, 63 leaves, 80% rows, 60% features\n"
        "Class weights 'cw_prior': training mix re-weighted to the mapped class shares\n"
        "Class = argmax of the mean probability over the 5 seeds", fc="#ececec", ec=BLUE)
    box(2, 0, 30, 9.5, "Maps", "20 m, 5 classes, 2017-2023\nclass + 5 probabilities")
    box(35, 0, 30, 9.5, "Spatial CV (OSM labels)", "5 folds over 12 km blocks")
    box(68, 0, 30, 9.5, "Hand-labelled test set", "325 points, stratified, 2023\nstratum-weighted macro-F1")
    arrow(24, 55, 24, 50); arrow(76, 55, 76, 50)
    arrow(24, 33, 40, 28); arrow(76, 33, 60, 28)
    arrow(46, 41.5, 54, 41.5)
    arrow(30, 13, 17, 9.5); arrow(50, 13, 50, 9.5); arrow(70, 13, 83, 9.5)
    ax.text(50, 43.2, "features\nat cells", fontsize=6.8, color=MUTED, ha="center", va="bottom")
    fig.savefig(OUT / "fig_pipeline.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    import sys
    want = sys.argv[1:] or ["pipeline", "products", "per_class", "map"]   # the map takes a few minutes
    for name in want:
        globals()[f"fig_{name}"]()
    print("figures written to", OUT)
