"""
The final-model report as a plain Word document (black text, plain headings, grid tables, grey figures).
Numbers come from the CSVs written by 02, 04 and 05 and from distances/; the prose is written here.

Usage:  python experiments/final_model/06_report.py      (needs python-docx)
Output: experiments/final_model/FINAL_MODEL_REPORT.docx
"""
import re
from pathlib import Path
import numpy as np, pandas as pd
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HERE = Path(__file__).resolve().parent
OUT = HERE / "FINAL_MODEL_REPORT.docx"
BLACK = RGBColor(0, 0, 0)
T = pd.read_csv(HERE / "strict/final_table.csv")
FIT = pd.read_csv(HERE / "strict/fit.csv")
BEN = pd.read_csv(HERE / "strict/benchmark.csv")
CAP = pd.read_csv(HERE / "strict/capture.csv")
RULE = pd.read_csv(HERE / "rule_check.csv")
SUB = pd.read_csv(HERE / "distances/subsets_strict.csv"); SUB = SUB[SUB.family == "straight"]
SUBP = pd.read_csv(HERE / "distances/subsets_persist.csv"); SUBP = SUBP[SUBP.family == "straight"]
SCR = pd.read_csv(HERE / "strict/screened.csv")


# ---------------------------------------------------------------- document setup
doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
for m in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
    setattr(sec, m, Cm(2.3))


def plain_font(style, size, bold=False, italic=False):
    style.font.name = "Arial"; style.font.size = Pt(size); style.font.bold = bold; style.font.italic = italic
    style.font.color.rgb = BLACK
    rpr = style.element.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts"); rpr.append(rf)
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        rf.attrib.pop(qn(a), None)
    for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rf.set(qn(a), "Arial")
    col = rpr.find(qn("w:color"))
    if col is not None:                                   # the default template colours headings by theme
        for a in ("w:themeColor", "w:themeShade", "w:themeTint"):
            col.attrib.pop(qn(a), None)


plain_font(doc.styles["Normal"], 11)
doc.styles["Normal"].paragraph_format.space_after = Pt(6)
doc.styles["Normal"].paragraph_format.line_spacing = 1.1
for name, size, before in (("Heading 1", 14, 16), ("Heading 2", 12, 12)):
    s = doc.styles[name]; plain_font(s, size, bold=True)
    s.paragraph_format.space_before = Pt(before); s.paragraph_format.space_after = Pt(4)
    s.paragraph_format.keep_with_next = True
plain_font(doc.styles["List Bullet"], 11)
doc.styles["List Bullet"].paragraph_format.space_after = Pt(3)

# page number in the footer
fp = sec.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
fld = OxmlElement("w:fldSimple"); fld.set(qn("w:instr"), "PAGE"); fp._p.append(fld)


def runs(p, text, size=None, italic=False):
    """add text to paragraph p; **...** is bold"""
    for i, part in enumerate(re.split(r"\*\*", text)):
        if part:
            r = p.add_run(part); r.bold = (i % 2 == 1); r.italic = italic
            if size:
                r.font.size = Pt(size)
    return p


def para(text, size=None, italic=False, align=None, after=None):
    p = runs(doc.add_paragraph(), text, size, italic)
    if align:
        p.alignment = align
    if after is not None:
        p.paragraph_format.space_after = Pt(after)
    return p


def bullets(items):
    for t in items:
        runs(doc.add_paragraph(style="List Bullet"), t)


def caption(text):
    para(text, size=9.5, italic=True, after=10)


def figure(path, width=16, text=None):
    doc.add_picture(str(HERE / path), width=Cm(width))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.paragraphs[-1].paragraph_format.keep_with_next = True
    if text:
        caption(text)


def table(header, rows, widths, size=9, groups=None):
    """grid table, bold header, no shading. groups: {row index: label} rows rendered as merged bold group lines"""
    groups = groups or {}
    t = doc.add_table(rows=1, cols=len(header)); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    for c, h in zip(t.rows[0].cells, header):
        c.text = ""; runs(c.paragraphs[0], f"**{h}**", size)
    for i, row in enumerate(rows):
        if i in groups:
            g = t.add_row().cells; m = g[0].merge(g[-1]); m.text = ""; runs(m.paragraphs[0], f"**{groups[i]}**", size)
        cells = t.add_row().cells
        for c, v in zip(cells, row):
            c.text = ""; runs(c.paragraphs[0], str(v), size)
    for row in t.rows:
        for c, w in zip(row.cells, widths):
            c.width = Cm(w)
            for p in c.paragraphs:
                p.paragraph_format.space_after = Pt(1); p.paragraph_format.space_before = Pt(1)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


MINUS = lambda s: re.sub(r"(?<![\w.])-(?=\d)", "−", s)        # a true minus sign: Word never breaks a line after it
f2 = lambda x: "" if pd.isna(x) else MINUS(f"{x:.2f}")
f3 = lambda x: "" if pd.isna(x) else MINUS(f"{x:+.3f}")
fit = FIT.set_index("sample")
pooled = fit.loc["pooled"]; current = fit.loc["pooled, current model (06 census)"]
nodw = fit.loc["pooled, final without the Dynamic World 'built' control"]
best = fit.loc["pooled, final with res %, non-res %, mix and WorldPop back in place of built %"]
ben = BEN.set_index("model").AUC_cv
cap = dict(zip(CAP.top_share_of_open_land.round(2), CAP.share_of_development))
tv = T.set_index("var")
OR = lambda v: f"× {tv.odds[v]:.2f}"

# ---------------------------------------------------------------- title
p = doc.add_paragraph(); r = p.add_run("Where open land gets built on in HMDA: the final land-use change model")
r.bold = True; r.font.size = Pt(16); p.paragraph_format.space_after = Pt(4)
para("Sai Nishant Pratapani, CE23BTECH11041", after=2)
para("Report for Prof. Naveen Eluru, 26 November 2026. New factors tested with Ethan Bobby Kurien.", size=10, after=14)

# ---------------------------------------------------------------- 1 summary
doc.add_heading("1. Summary", level=1)
bullets([
    "**The model.** A binary logit of whether an open 20 m cell in HMDA is built on within 3 years, for 2017 to 2020 "
    "and 2020 to 2023, with 24 factors measured at or before the start of each period. Development is confirmed by "
    "two sources: our land-use map and Google Open Buildings.",
    f"**How good it is.** Held-out AUC {pooled.AUC_cv:.3f}, scored on whole 4 km tiles the model never saw "
    f"(previous model {current.AUC_cv:.3f}). Fitted on 2017 to 2020 alone it predicts 2020 to 2023 at "
    f"{pooled.AUC_transfer_17to20:.3f}. A flexible machine-learning model on the same factors reaches only "
    f"{ben.iloc[3]:.3f}. The top 10% of open land by predicted probability holds {cap[0.1]*100:.0f}% of all development.",
    f"**What drives development.** The edge of the city (it peaks where about {tv.est['built_peak']:.0f}% of the "
    f"surroundings is built), travel time to the old CBD beyond about 35 minutes, night lights, recent building "
    f"nearby, barren rather than farmed land, distance from the village core, and manufacturing zones. Tree "
    f"cover, lake buffers, restricted land, protected zones, slope and rocky ground hold it back.",
    "**Correlated distances (Prof. Eluru's question).** Across all 127 combinations of the seven distance factors, "
    "dense city, old CBD, ORR and major road keep their sign every time. Airport, HITEC City and metro flip sign "
    "depending on the others and are left out. The same check removed WorldPop (a copy of night lights) and the "
    "three land-use shares that reversed each other.",
    "**Every factor has an explanation** under the strict change rule, and every factor keeps its sign in both "
    "periods. The persistence rule agrees on 25 of 29 terms; where it differs, it repeats odd signs we had "
    "already traced to map-only changes.",
])

# ---------------------------------------------------------------- 2 data and method
doc.add_heading("2. Data and method", level=1)
doc.add_heading("2.1 Outcome and sample", level=2)
para("The unit is a 20 m cell that is open land (not built, not water) in our land-use map at the start of a "
     "period. It counts as built on if, three years later, our map calls it built and Google Open Buildings shows "
     "a building gain on it (the strict rule). We use two periods, 2017 to 2020 and 2020 to 2023, pooled with a "
     "period dummy. Each period has 60,000 sampled cells; changes are over-sampled and carry weights, so rates and "
     "the model constant can be put back to the population scale (King and Zeng 2001). At population scale, "
     "0.235% of open land is built on per three years.")
doc.add_heading("2.2 Candidate factors", level=2)
para("49 candidates in 12 groups, each measured at or before the start of its period so that none can be a "
     "consequence of the change: the land's state a year before (Dynamic World, Sentinel-2), land use within 1 km, "
     "recent building nearby, night lights, road-network travel time on OSM roads as mapped at the start, 2017 "
     "polling stations, terrain and lakes, restricted land, Economic Census 2013 and Census 2011 village data, "
     "and the HMDA master plan 2031 zones. Ethan Bobby Kurien tested the new ones (travel time, recent "
     "building, polling stations, satellite factors) on 18 November; here they were rebuilt for every sampled "
     "cell.")
doc.add_heading("2.3 Estimation and selection", level=2)
bullets([
    "Binary logit with standard errors clustered by 4 km tile, following the vacant-land models of the Florida "
    "report (Eluru et al. 2025, Tables 18 and 94).",
    "Backward elimination: drop the least significant factor until every |t| is at least 1.96. District and "
    "period are always kept.",
    "Explainability screen: a factor whose sign we cannot explain is removed and the selection is rerun (section 4.3).",
    "Accuracy is held-out: five folds of whole 4 km tiles, so the model is always scored on land it never saw.",
])

# ---------------------------------------------------------------- 3 results
doc.add_heading("3. Results", level=1)
doc.add_heading("3.1 The final model", level=2)
para("Table 1 gives the estimates. The odds ratio is for the change shown: × 1.41 means the odds of the cell "
     "being built on within three years rise by 41%; × 0.40 means they fall by 60%.")
rows, groups, last = [], {}, None
for _, r in T.iterrows():
    if r["var"] == "const":
        rows.append(["Constant (corrected for the sample design)", f3(r.est), f2(r.t), "", "", "", ""]); continue
    if r.group != last:
        groups[len(rows)] = r.group; last = r.group
    if r["var"] == "built_peak":
        rows.append([f"→ together: peak at {r.est:.0f}% built; × {r.odds:.2f} at the peak vs fully open", "", "", "", "", "", ""])
        continue
    ci = "" if pd.isna(r.odds_lo) else f" [{r.odds_lo:.2f}, {r.odds_hi:.2f}]"
    lab = str(r.label).strip().replace("  → total slope beyond the knot (sum of the two rows above)", "→ total slope beyond 35 min")
    rows.append([lab, f3(r.est), f2(r.t), f"{r.odds:.2f}{ci}", r.odds_for, f3(r.est_17_20), f3(r.est_20_23)])
table(["Factor", "Estimate", "t", "Odds ratio [95% CI]", "For", "2017-20", "2020-23"], rows,
      [5.4, 1.7, 1.4, 2.9, 1.8, 1.6, 1.6], size=8, groups=groups)
caption(f"Table 1. Final model, strict rule, pooled 2017 to 2023: {int(pooled.cells):,} cells, {int(pooled.changes):,} "
        f"changes, {int(pooled.parameters)} parameters, ρ² {pooled.rho2:.3f}. t from standard errors clustered by 4 km "
        f"tile. Built share enters with its square and CBD time with a bend at 35 minutes; read the → rows for those.")
figure("strict/fig_odds.png", 16, "Figure 1. Odds ratio of each factor for the change in brackets, with 95% intervals.")

doc.add_heading("3.2 How good is the model?", level=2)
para(f"AUC is the chance that a cell which was built on gets a higher predicted probability than one which was "
     f"not: 0.5 is a coin toss, 1.0 is perfect. Ours is {pooled.AUC_cv:.3f}, measured on held-out tiles. Table 2 "
     "puts it next to simpler and more flexible models on the same cells and folds.")
table(["Model", "Held-out AUC"],
      [["District and period only", f"{ben.iloc[0]:.3f}"],
       ["Distance to the dense city only", f"{ben.iloc[1]:.3f}"],
       ["Previous model (11 November)", f"{current.AUC_cv:.3f}"],
       ["**Final model**", f"**{pooled.AUC_cv:.3f}**"],
       ["LightGBM on the same 24 factors", f"{ben.iloc[3]:.3f}"]], [9, 3], size=9.5)
caption("Table 2. Held-out AUC, five folds of whole 4 km tiles, strict rule.")
bullets([
    f"**Being near the city does most of the work** (0.80 from that alone). The other factors add about 0.08 and "
    "explain which land near the city gets built.",
    f"**The logit is close to the ceiling.** LightGBM on the same factors is only {ben.iloc[3] - pooled.AUC_cv:.3f} "
    "higher, so the readable straight-line form gives up very little.",
    f"**It holds over time:** fitted on 2017 to 2020 only, it scores {pooled.AUC_transfer_17to20:.3f} on 2020 to 2023.",
    f"**Probabilities are also better** than the previous model's: held-out log-loss {pooled.logloss_cv:.4f} against "
    f"{current.logloss_cv:.4f}.",
])
table(["Open land ranked by predicted probability", "Share of all development it holds"],
      [[f"Top {int(q*100)}%", f"{cap[q]*100:.0f}%"] for q in (0.05, 0.1, 0.2, 0.3, 0.5)], [8, 5], size=9.5)
caption("Table 3. The model as a screening tool, at population scale (sampling weights), held-out predictions.")
para("AUC ranks land; it does not say how much will be built. The rate comes from the constant and the weights "
     "and depends on the change rule (section 4.5). The factors are measured before the change, which rules out "
     "reverse timing but not missing causes such as land prices, layout approvals and ownership.")

doc.add_heading("3.3 Where the model expects development", level=2)
figure("strict/fig_map.png", 16, "Figure 2. Predicted and observed share of open land built on in three years, per "
       "~3 km hexagon, at population scale. The two correlate at r = 0.85.")

# ---------------------------------------------------------------- 4 checks
doc.add_heading("4. Checks behind the factor list", level=1)
doc.add_heading("4.1 Do the distance factors distort each other?", level=2)
para("In a logit each factor multiplies the odds by e^(b·Δx), so a wrong coefficient is a multiplicative error. "
     "When two factors move together, the data fix their combined effect but not how to split it, and one can "
     "take a wrong sign while the other compensates. We fitted all 127 combinations of the seven distances (on "
     "the same non-distance controls) and looked at each distance's coefficient in every combination that "
     "contains it (Table 4, Figure 3).")
NAMES = {"ln_d_urban": "Dense city", "ln_d_cbd": "Old CBD", "ln_d_orr": "ORR interchange", "ln_d_major_road": "Major road",
         "ln_d_airport": "Airport", "ln_d_jobs": "HITEC City / FD", "ln_d_metro": "Metro station"}
rows = []
for v, nm in NAMES.items():
    b, t = SUB[f"b_{v}"].dropna(), SUB[f"t_{v}"].dropna(); bp = SUBP[f"b_{v}"].dropna()
    rows.append([nm, MINUS(f"{b.min():+.3f} to {b.max():+.3f}"), f"{(b < 0).mean()*100:.0f}%", f"{(t.abs() >= 1.96).mean()*100:.0f}%",
                 f"{(bp < 0).mean()*100:.0f}%", "kept" if (b < 0).all() and (t.abs() >= 1.96).all() else "left out"])
table(["Distance (ln km)", "Coefficient range", "Negative (strict)", "Significant (strict)", "Negative (persistence)", "Decision"],
      rows, [3.4, 3.4, 2.2, 2.2, 2.4, 1.8], size=8.5)
caption("Table 4. Each distance across the 64 combinations that contain it. Negative = closer means more building.")
figure("distances/fig_subsets.png", 16, "Figure 3. Odds when half as far, in every combination that contains the "
       "distance. Filled: significant; hollow: not.")
bullets([
    "**Stable:** dense city, old CBD, ORR and major road are negative and significant in every combination; their "
    "size moves (the CBD most, as it shares its signal with the others) but never their sign.",
    "**Unstable:** airport, HITEC City and metro are negative in only about half the combinations and almost never "
    "significant. Metro is nearly a copy of CBD distance (r = 0.88); adding the CBD alone moves metro's coefficient "
    "by +375%, past zero. They are left out.",
    "**Prediction did not suffer** from putting all seven in at once (held-out log-loss 0.2517 against 0.2516 for "
    "the best four); the reading of the coefficients did. That is why the check matters.",
    "Straight-line distance and road-network travel time to the same place correlate at 0.92 to 0.95, so the model "
    "uses one or the other. Network time fits better and is used for the CBD.",
])
figure("distances/fig_corr.png", 14.5, "Figure 4. Correlation of the distance factors (darker = stronger; the number "
       "gives the sign).")

doc.add_heading("4.2 The same problem in the urban-intensity factors", level=2)
bullets([
    "Night lights and WorldPop correlate at r = 0.91 (WorldPop's population model uses night lights among its "
    "inputs). Next to night lights, WorldPop turns negative. Night lights stay; WorldPop is left out "
    "(BIC +37, AUC −0.0002).",
    "Residential %, non-residential % and land-use mix are computed from the same 1 km shares and reversed each "
    "other's signs. They are replaced by one built share and its square, which gives a clean inverted U: × 1.65 "
    "at 20% built, peak × 1.92 at 38%, × 0.89 at 80%, against fully open surroundings. The best-fitting but "
    f"unreadable version would lower BIC by {pooled.BIC - best.BIC:.0f} and raise AUC by {best.AUC_cv - pooled.AUC_cv:.3f}.",
])

doc.add_heading("4.3 Explainability screen", level=2)
para("Four factors passed the significance test but had signs we could not explain. They are not in the final "
     "model; putting all four back would change held-out AUC by only 0.0003.")
REASON = {"elev_100m": "negative on its own, positive in the model, not significant in 2017 to 2020",
          "in_ghmc": "a control for census data inside GHMC; with the census factors eliminated it has no job, and its sign flips",
          "road_10km": "weak; negative in the model although expected positive and positive on its own",
          "ln_popdens_vill": "weak; negative in the model although expected positive and positive on its own"}
table(["Factor", "Why it is out"], [[l, REASON.get(f, r)] for f, l, r in SCR[["factor", "label", "reason"]].itertuples(index=False)],
      [6, 10.5], size=9)
caption("Table 5. Factors removed by the explainability screen.")

doc.add_heading("4.4 The ORR", level=2)
para("Travel time to an ORR interchange correlates at 0.85 with being beyond 35 minutes from the old CBD, because "
     "the ORR runs along that ring. With the ring in the model the ORR adds nothing (t 0.6), so we cannot claim an "
     "ORR effect separate from the city ring. The CBD bend itself is clear: inside 35 minutes, land farther out is "
     "built more (the old city is full); beyond it, half the travel time means "
     f"{OR('tt_cbd_beyond_total')} the odds.")

doc.add_heading("4.5 The change rule", level=2)
para("Our maps alone (built in the last two yearly maps, the persistence rule) give about six times more change "
     "than the strict rule. Re-estimating the final 24 factors on the persistence outcome:")
NM = dict(zip(T["var"], T["label"]))
rows = [[NM[r["var"]], f3(r.strict_est), f3(r.persist_est)] for _, r in RULE.iterrows() if not r.same_sign]
table(["Factor", "Strict", "Persistence"], rows, [10, 3, 3], size=9)
caption(f"Table 6. The terms whose sign differs between the rules ({int(RULE.same_sign.sum())} of {len(RULE)} agree).")
para("Tree cover, slope and village-core distance are the odd signs we had already traced to changes that only "
     "the map sees. Under persistence, the Dynamic World 'already partly built' control also becomes enormous "
     "(t 39), so much of the extra change was land that already looked built. The strict rule is therefore the "
     "main model; the eyeball check of sample cells remains the proper test.")

# ---------------------------------------------------------------- 5 left out
doc.add_heading("5. Factors left out", level=1)
table(["Factor", "Reason"], [
    ["Airport, HITEC City, metro distance", "sign flips with the other distances (section 4.1)"],
    ["ORR travel time", "cannot be separated from the 35-minute city ring (section 4.4)"],
    ["Straight-line CBD and ORR distance", "replaced by road-network travel time"],
    ["WorldPop", "copy of night lights (section 4.2)"],
    ["Residential %, non-residential %, land-use mix", "replaced by built share and its square"],
    ["Distance to the dense city", "not significant once built share is in (r −0.81)"],
    ["Census socio-economic factors, IT jobs, jobs within 5 km", "not significant"],
    ["Residential, peri-urban, commercial and public zones; GO 111", "not significant once the land's state is known"],
    ["Elevation, inside GHMC, road length, village density", "explainability screen (section 4.3)"],
    ["UDISE school factors", "raw data not on this machine; the polling-station distance carries the same signal"],
], [7, 9.5], size=9)

# ---------------------------------------------------------------- 6 limitations
doc.add_heading("6. Limitations", level=1)
bullets([
    "Association, not causation: land prices, layout approvals and ownership are missing.",
    "Selection at |t| of 1.96 is generous with 120,000 cells. Four factors are weak (|t| below 3.42, the BIC line): "
    "major road, height above drainage, lake distance and the large-firm share.",
    "The 35-minute bend, the built-share square and the screen were chosen on the same data they are scored on. "
    "With few choices and 120,000 cells the optimism is small, but a clean test needs new years.",
    "The strict rule probably misses some real change (0.235% per three years looks low); the eyeball check is "
    "still to be done.",
])

# ---------------------------------------------------------------- 7 questions
doc.add_heading("7. Questions for discussion", level=1)
for q in [
    f"Keep the Dynamic World 'already partly built' control in the main model? Without it, AUC is {nodw.AUC_cv:.3f} "
    "and no other factor changes sign.",
    "Distance to the village core flips between the change rules. Keep it, or wait for the eyeball check?",
    "Keep the four weak factors (|t| of 1.96 or more, as in the Florida tables) or use the stricter 3.42?",
    "Can elevation, inside GHMC, road length or village density be explained? Then they can go back in.",
    "Is 'the ORR cannot be separated from the city ring' acceptable for the paper?",
]:
    runs(doc.add_paragraph(style="List Number"), q)
plain_font(doc.styles["List Number"], 11)

# ---------------------------------------------------------------- appendix
doc.add_heading("Appendix: why each factor makes sense", level=1)
WHY = [
    ("Tree cover on the cell", "Clearing trees costs money; wooded plots are often orchards, forest edges or government land."),
    ("Bare-ground probability", "Barren land earns no farm income and is cheap to clear."),
    ("Cropping intensity", "Actively farmed land earns an income, so owners hold on to it."),
    ("Already looks partly built (control)", "Construction already under way, or buildings our start map missed."),
    ("Built share and its square", "Development happens at the edge of the city: open country is too remote, built-up areas have no land left."),
    ("Trees within 1 km", "Forest and park surroundings are protected or remote."),
    ("Recent building nearby", "Developers follow active fronts: approvals, roads and buyers are already there."),
    ("Night lights", "More households, shops and services nearby."),
    ("CBD time within 35 minutes", "Inside the ring the old city is full and dear, so building is pushed out toward the ring."),
    ("CBD time beyond 35 minutes", "Outside the ring, closer to the city means more demand."),
    ("Major road", "Road access cuts the cost of building."),
    ("Polling stations within 1 km", "Old dense settlements leave small plots with many owners, hard to assemble."),
    ("Distance to the village core", "New layouts go on fresh land away from village cores (strict rule)."),
    ("Slope; relief", "Steep and rocky ground costs more to build on."),
    ("Height above the nearest drain", "Low, flood-prone land is avoided (Florida's flood-zone factor)."),
    ("Lake distance; within 100 m of a lake", "Lake buffers and low ground around lakes are held back."),
    ("Restricted land", "Military, forest, protected or airport land is not available."),
    ("Manufacturing share of jobs", "Industrial surroundings are not where housing goes; land zoned for industry does get built."),
    ("Large-firm share of jobs", "Large employers anchor development around them."),
    ("Manufacturing zone; protected zone", "Industrial parks get built out; protected land is not meant for building."),
]
table(["Factor", "Reason"], [list(w) for w in WHY], [5.5, 11], size=9)

doc.save(OUT)
print("written", OUT)
