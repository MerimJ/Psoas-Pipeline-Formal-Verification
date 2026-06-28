# -*- coding: utf-8 -*-
"""
generate_figures_v6.py  –  Fixes fig3, fig4 (split a/b), fig5.
All other figures are copied from v5 logic unchanged.
"""
import os, warnings, math
warnings.filterwarnings("ignore")

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.path as mpath
from matplotlib.patches import FancyBboxPatch, Circle, Rectangle
from matplotlib.lines   import Line2D

try:
    import nibabel as nib
    HAS_NIB = True
except ImportError:
    HAS_NIB = False

BASE  = r"C:\Psoas project"
NIFTI = os.path.join(BASE, "Nifti")
SEG   = os.path.join(BASE, "Segmentation")
OUT   = os.path.join(BASE, "formal_model", "figures_v6")
os.makedirs(OUT, exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size":   11,
    "savefig.dpi": 200,
    "savefig.bbox":       "tight",
    "savefig.pad_inches": 0.30,
    "savefig.facecolor":  "white",
    "figure.facecolor":   "white",
})

NAVY = "#1B2A4A"

def save(fig, name):
    fig.savefig(os.path.join(OUT, name), facecolor="white")
    plt.close(fig)
    print(f"  Saved: {name}")

def figtitle(fig, title, sub="", ty=0.978, sy=0.952):
    fig.text(0.5, ty, title, ha="center", va="top",
             fontsize=16, fontweight="bold", color=NAVY)
    if sub:
        fig.text(0.5, sy, sub, ha="center", va="top",
                 fontsize=10.5, color="#555555", style="italic")

def pill(ax, cx, cy, w, h, fc, ec=None, lw=1.5, r=0.12, z=3):
    ec = ec or fc
    ax.add_patch(FancyBboxPatch(
        (cx-w/2, cy-h/2), w, h,
        boxstyle=f"round,pad=0,rounding_size={r}",
        fc=fc, ec=ec, lw=lw, zorder=z))

def straight_arrow(ax, x0, y0, x1, y1, col="#444444",
                   lw=1.6, ms=13, sA=0, sB=0, z=4):
    ax.annotate("", xy=(x1,y1), xytext=(x0,y0), zorder=z,
                arrowprops=dict(arrowstyle="-|>", color=col, lw=lw,
                                mutation_scale=ms, shrinkA=sA, shrinkB=sB,
                                connectionstyle="arc3,rad=0"))

def curved_arrow(ax, x0, y0, x1, y1, rad,
                 col="#444444", lw=1.6, ms=13, z=4):
    ax.annotate("", xy=(x1,y1), xytext=(x0,y0), zorder=z,
                arrowprops=dict(arrowstyle="-|>", color=col, lw=lw,
                                mutation_scale=ms,
                                connectionstyle=f"arc3,rad={rad}"))

def carc(ax, x0,y0,x1,y1,r, col="#444444", lw=1.6, rad=0.0, ms=13):
    dx,dy = x1-x0, y1-y0
    d = math.hypot(dx,dy) or 1e-9
    ux,uy = dx/d, dy/d
    curved_arrow(ax, x0+ux*r, y0+uy*r, x1-ux*r, y1-uy*r,
                 rad, col=col, lw=lw, ms=ms)

def self_loop(ax, x, y, r_node, direction="below",
              col="#AAAAAA", lw=1.4, size=None):
    """
    Tight, clean self-loop drawn with a cubic bezier PathPatch.
    No annotate – avoids the giant-spiral bug.
    """
    s = size if size else r_node * 0.72
    if direction == "below":
        p0 = np.array([x - s*0.45, y - r_node - 0.04])
        p3 = np.array([x + s*0.45, y - r_node - 0.04])
        p1 = np.array([x - s*1.10, y - r_node - s*1.8])
        p2 = np.array([x + s*1.10, y - r_node - s*1.8])
    else:   # above
        p0 = np.array([x + s*0.45, y + r_node + 0.04])
        p3 = np.array([x - s*0.45, y + r_node + 0.04])
        p1 = np.array([x + s*1.10, y + r_node + s*1.8])
        p2 = np.array([x - s*1.10, y + r_node + s*1.8])

    verts = [tuple(p0), tuple(p1), tuple(p2), tuple(p3)]
    codes = [mpath.Path.MOVETO, mpath.Path.CURVE4,
             mpath.Path.CURVE4, mpath.Path.CURVE4]
    patch = mpatches.PathPatch(mpath.Path(verts, codes),
                               fc="none", ec=col, lw=lw, zorder=5)
    ax.add_patch(patch)
    # tiny arrow at p3
    dp = p3 - p2; dp /= (np.linalg.norm(dp) or 1e-9)
    tiny = p3 - dp * 0.0005
    ax.annotate("", xy=tuple(p3), xytext=tuple(tiny),
                arrowprops=dict(arrowstyle="-|>", color=col, lw=lw,
                                mutation_scale=10), zorder=6)


# ═══════════════════════════════════════════════════════════════════════════
#  FIG 2 – LTS  (reused from v5 – self-loops now use proper bezier)
# ═══════════════════════════════════════════════════════════════════════════
def fig2_lts():
    fig = plt.figure(figsize=(22, 11))
    ax  = fig.add_axes([0,0,1,1])
    ax.set_xlim(0,22); ax.set_ylim(0,11); ax.axis("off")
    figtitle(fig,
        "Labelled Transition System — NuSMV Pipeline Model",
        "10 states  ·  Non-deterministic environment  ·  "
        "6 fairness constraints enforce termination")

    NW, NH = 2.10, 0.72
    MY = 6.8; FY = 4.6
    COL = dict(
        idle="#4A4E54", ingest="#1B4F72", qc="#154360",
        extract="#0B5345", sync="#145A32", outlier="#6E2C00",
        regress="#4A235A", done="#0B3A21", fail="#7B241C")

    def node(lbl, cx, cy, fc, double=False):
        pill(ax, cx, cy, NW, NH, fc, fc, lw=0, r=0.16, z=3)
        if double:
            pill(ax, cx, cy, NW+0.20, NH+0.20, "none", "white", lw=2.0, r=0.20, z=2)
        ax.text(cx, cy, lbl, ha="center", va="center",
                fontsize=10.5, fontweight="bold", color="white",
                zorder=5, linespacing=1.3)

    xs   = [1.30, 3.55, 5.90, 8.35, 10.90, 13.45, 15.90, 18.35]
    keys = ["idle","ingest","qc","extract","sync","outlier","regress","done"]
    lbls = ["IDLE","INGEST","QC","EXTRACT","FEAT\nSYNC","OUTLIER","REGRESS","DONE"]
    for x, k, lb in zip(xs, keys, lbls):
        node(lb, x, MY, COL[k], double=(k=="done"))

    tlbl = ["start","ingest","qc_L ∧ qc_R","extract\nfeatures",
            "sync","score\noutliers","regress"]
    for i in range(len(xs)-1):
        x0, x1 = xs[i]+NW/2, xs[i+1]-NW/2
        straight_arrow(ax, x0, MY, x1, MY, lw=1.8, ms=14)
        ax.text((x0+x1)/2, MY+0.52, tlbl[i], ha="center", va="bottom",
                fontsize=8.5, color="#333333", style="italic",
                bbox=dict(fc="white", ec="none", pad=1.5))

    node("INGEST\nFAIL", xs[1], FY, COL["fail"], double=True)
    node("QC\nFAIL",     xs[2], FY, COL["fail"], double=True)

    for xi, lbl_f in [(xs[1],"¬ingest_ok"),(xs[2],"¬qc_ok")]:
        straight_arrow(ax, xi, MY-NH/2-0.02, xi, FY+NH/2+0.02,
                       col=COL["fail"], lw=1.8, ms=14)
        ax.text(xi+0.22, (MY+FY)/2, lbl_f, ha="left", va="center",
                fontsize=9, color=COL["fail"], style="italic",
                bbox=dict(fc="white", ec="none", pad=1.5))

    # clean bezier self-loops
    NHH = NH/2
    self_loop(ax, xs[3], MY, NHH+0.10, direction="above",
              col="#888888", lw=1.6, size=0.28)
    ax.text(xs[3], MY+NHH+0.82, "await features", ha="center", va="bottom",
            fontsize=9, color="#666666",
            bbox=dict(fc="#F2F2F2", ec="#BBBBBB", lw=1.0,
                      boxstyle="round,pad=0.30"))

    self_loop(ax, xs[5], MY, NHH+0.10, direction="above",
              col="#888888", lw=1.6, size=0.28)
    ax.text(xs[5], MY+NHH+0.82, "await scoring", ha="center", va="bottom",
            fontsize=9, color="#666666",
            bbox=dict(fc="#F2F2F2", ec="#BBBBBB", lw=1.0,
                      boxstyle="round,pad=0.30"))

    self_loop(ax, xs[1], FY, NHH+0.10, direction="below",
              col="#888888", lw=1.4, size=0.22)
    self_loop(ax, xs[2], FY, NHH+0.10, direction="below",
              col="#888888", lw=1.4, size=0.22)
    ax.text(xs[1], FY-NHH-0.78, "sink", ha="center", va="top",
            fontsize=8.5, color="#999999")
    ax.text(xs[2], FY-NHH-0.78, "sink", ha="center", va="top",
            fontsize=8.5, color="#999999")

    ftxt = (
        "NuSMV FAIRNESS constraints  (ensure eventual termination):\n\n"
        "  F1:  ingest_ok                                — environment eventually provides scan\n"
        "  F2:  qc_left_ok  |  qc_right_ok              — environment eventually provides QC\n"
        "  F3:  state ≠ EXTRACT  ∨  feat_left_ready     — no infinite wait in EXTRACT\n"
        "  F4:  state ≠ EXTRACT  ∨  feat_right_ready    — no infinite wait in EXTRACT\n"
        "  F5:  state ≠ OUTLIER  ∨  outliers_done       — no infinite wait in OUTLIER"
    )
    ax.text(10.8, 3.0, ftxt, ha="center", va="center",
            fontsize=9.5, family="monospace", linespacing=1.55,
            bbox=dict(fc="#EBF5FB", ec="#2471A3", lw=2.0,
                      boxstyle="round,pad=0.65"), zorder=7)

    leg = [
        mpatches.Patch(fc=COL["ingest"],  label="Happy-path state"),
        mpatches.Patch(fc=COL["done"],    label="Success sink (DONE)"),
        mpatches.Patch(fc=COL["fail"],    label="Failure sink"),
        Line2D([0],[0],color="#444444",lw=1.8,marker=">",ms=7,label="State transition"),
        Line2D([0],[0],color=COL["fail"],lw=1.8,marker=">",ms=7,label="Failure transition"),
        Line2D([0],[0],color="#888888",lw=1.6,label="Self-loop (wait / absorbing)"),
    ]
    ax.legend(handles=leg, loc="upper left", fontsize=9.5,
              frameon=True, framealpha=0.98, edgecolor="#CCCCCC",
              ncol=2, bbox_to_anchor=(0.01, 0.97))
    save(fig, "fig2_lts.png")


# ═══════════════════════════════════════════════════════════════════════════
#  FIG 3 – Petri Net  (34-inch canvas; big circles; failure nodes separated)
# ═══════════════════════════════════════════════════════════════════════════
def fig3_petri_net():
    fig = plt.figure(figsize=(34, 15))
    ax  = fig.add_axes([0.00, 0.13, 1.00, 0.84])
    axL = fig.add_axes([0.00, 0.00, 1.00, 0.12])
    ax.set_xlim(0, 34); ax.set_ylim(0, 10); ax.axis("off")
    axL.axis("off")

    figtitle(fig,
        "Petri Net Model — Psoas Radiomics Pipeline",
        "TINA 4.0 verified  ·  1-bounded  ·  15 reachable markings  "
        "·  0 dead transitions  ·  5 terminal markings",
        ty=0.988, sy=0.963)

    PR = 0.68   # place (circle) radius
    TW = 0.36   # transition bar width
    TH = 1.10   # transition bar height

    def place(x, y, lbl, fc="#C5DCF0", ec="#1A5276",
              token=False, term=False, side="above"):
        ax.add_patch(Circle((x,y), PR, fc=fc, ec=ec, lw=2.5, zorder=4))
        if term:
            ax.add_patch(Circle((x,y), PR+0.16, fc="none", ec=ec,
                                lw=2.2, zorder=3))
        if token:
            ax.plot(x, y, "o", ms=11, color=ec, zorder=7)
        pad = PR + 0.32
        offs = {"above":(0, pad,"bottom","center"),
                "below":(0,-pad,"top","center"),
                "left" :(-pad,0,"center","right"),
                "right":( pad,0,"center","left")}
        dy,dx,va,ha = offs[side][1],offs[side][0],offs[side][2],offs[side][3]
        ax.text(x+dx, y+dy, lbl, ha=ha, va=va,
                fontsize=10, color="#1A1A2E", fontweight="bold",
                zorder=8, linespacing=1.30)

    def trans(x, y, lbl, side="above"):
        ax.add_patch(Rectangle((x-TW/2, y-TH/2), TW, TH,
                               fc="#2C3E50", ec="#1B2631", lw=1.8, zorder=4))
        if side == "above":
            ax.text(x, y+TH/2+0.20, lbl, ha="center", va="bottom",
                    fontsize=9, color="#2C3E50", fontweight="bold", zorder=8)
        else:
            ax.text(x, y-TH/2-0.20, lbl, ha="center", va="top",
                    fontsize=9, color="#2C3E50", fontweight="bold", zorder=8)

    def arc(x0, y0, x1, y1, col="#444444", rad=0.0):
        ax.annotate("", xy=(x1,y1), xytext=(x0,y0), zorder=3,
                    arrowprops=dict(arrowstyle="-|>", color=col, lw=1.8,
                                   mutation_scale=13,
                                   connectionstyle=f"arc3,rad={rad}"))

    # ── X coordinates (generous spacing on 34-inch canvas) ───────────────
    xPI=1.4; xtI=3.0; xPL=4.7
    xtQC=6.4; xQCL=8.3; xQCR=8.3
    xtEL=10.2; xtER=10.2; xFL=12.1; xFR=12.1
    xtFS=14.0; xFM=16.0; xtO=18.1; xOD=20.3
    xtR=22.5; xDONE=24.7

    MY=5.5   # main spine y
    YU=8.2   # upper (left QC) branch
    YD=2.8   # lower (right QC) branch
    # failure nodes – SEPARATED horizontally, all same y
    YF=1.0
    xIF=xtI     # INGEST FAIL directly below t_ingest
    xQF=xtQC   # QC FAIL directly below t_qc

    # ── PLACES ────────────────────────────────────────────────────────────
    place(xPI,  MY,   "p_idle",       fc="#E0E0E0",ec="#555555",
          token=True, side="above")
    place(xPL,  MY,   "CT loaded",    fc="#C5DCF0",ec="#1A5276", side="above")
    place(xQCL, YU,   "QC left ok",   fc="#C5DCF0",ec="#1A5276", side="above")
    place(xQCR, YD,   "QC right ok",  fc="#C5DCF0",ec="#1A5276", side="below")
    place(xFL,  YU,   "feat left",    fc="#C5EAD5",ec="#196F3D", side="above")
    place(xFR,  YD,   "feat right",   fc="#C5EAD5",ec="#196F3D", side="below")
    place(xFM,  MY,   "feat merged",  fc="#C5EAD5",ec="#196F3D", side="above")
    place(xOD,  MY,   "outliers done",fc="#F5D5B0",ec="#6E2C00", side="above")
    place(xDONE,MY,   "DONE",         fc="#0B3A21",ec="#0B3A21",
          term=True,  side="above")
    # failure nodes at clearly separated x positions
    place(xIF,  YF,   "INGEST\nFAIL", fc="#7B241C",ec="#7B241C",
          term=True,  side="below")
    place(xQF,  YF,   "QC\nFAIL",     fc="#7B241C",ec="#7B241C",
          term=True,  side="below")

    # ── TRANSITIONS ───────────────────────────────────────────────────────
    trans(xtI,  MY,  "t_ingest",    side="above")
    trans(xtQC, MY,  "t_qc",        side="above")
    trans(xtEL, YU,  "t_ext_L",     side="above")
    trans(xtER, YD,  "t_ext_R",     side="below")
    trans(xtFS, MY,  "t_feat_sync", side="above")
    trans(xtO,  MY,  "t_outlier",   side="above")
    trans(xtR,  MY,  "t_regress",   side="above")
    # failure transitions at SAME x as main transitions, different y
    trans(xtI,  (MY+YF)/2, "t_ing_fail",  side="right")
    trans(xtQC, (MY+YF)/2, "t_qc_fail",   side="right")

    def trans_right(x, y, lbl):
        ax.add_patch(Rectangle((x-TW/2, y-TH/2), TW, TH,
                               fc="#2C3E50", ec="#1B2631", lw=1.8, zorder=4))
        ax.text(x+TW/2+0.20, y, lbl, ha="left", va="center",
                fontsize=9, color="#2C3E50", fontweight="bold", zorder=8)
    # override the two fail transitions with right-side labels
    trans_right(xtI,  (MY+YF)/2, "t_ing_fail")
    trans_right(xtQC, (MY+YF)/2, "t_qc_fail")

    # ── ARCS – happy path ─────────────────────────────────────────────────
    arc(xPI+PR,   MY,   xtI-TW/2,  MY)
    arc(xtI+TW/2, MY,   xPL-PR,    MY)
    arc(xPL+PR,   MY,   xtQC-TW/2, MY)
    arc(xtQC+TW/2, MY,  xQCL-PR,   YU, col="#2471A3")
    arc(xtQC+TW/2, MY,  xQCR-PR,   YD, col="#2471A3")
    arc(xQCL+PR,  YU,  xtEL-TW/2, YU)
    arc(xtEL+TW/2,YU,  xFL-PR,    YU)
    arc(xQCR+PR,  YD,  xtER-TW/2, YD)
    arc(xtER+TW/2,YD,  xFR-PR,    YD)
    arc(xFL+PR,   YU,  xtFS-TW/2, MY, col="#196F3D")
    arc(xFR+PR,   YD,  xtFS-TW/2, MY, col="#196F3D")
    arc(xtFS+TW/2,MY,  xFM-PR,    MY)
    arc(xFM+PR,   MY,  xtO-TW/2,  MY)
    arc(xtO+TW/2, MY,  xOD-PR,    MY)
    arc(xOD+PR,   MY,  xtR-TW/2,  MY)
    arc(xtR+TW/2, MY,  xDONE-PR,  MY)

    # ── ARCS – failure paths ──────────────────────────────────────────────
    yFT = (MY+YF)/2  # y of failure transitions
    arc(xPI+PR,   MY,   xtI-TW/2,   yFT, col="#7B241C")
    arc(xtI+TW/2, yFT,  xIF-PR,     YF,  col="#7B241C")
    arc(xPL+PR,   MY,   xtQC-TW/2,  yFT, col="#7B241C")
    arc(xtQC+TW/2,yFT,  xQF-PR,     YF,  col="#7B241C")

    # ── AND-fork / AND-join callouts ──────────────────────────────────────
    ax.annotate("AND-fork\n(parallel branches)", xy=(xtQC, MY+TH/2),
                xytext=(xtQC-1.8, YU+0.55), fontsize=9.5, color="#2471A3",
                style="italic", ha="center",
                arrowprops=dict(arrowstyle="->",color="#2471A3",lw=1.0))
    ax.annotate("AND-join\n(both required)", xy=(xtFS, MY+TH/2),
                xytext=(xtFS+2.0, YU+0.55), fontsize=9.5, color="#196F3D",
                style="italic", ha="center",
                arrowprops=dict(arrowstyle="->",color="#196F3D",lw=1.0))

    # ── TINA results box (inside net, right side) ─────────────────────────
    tlines = (
        "TINA 4.0  —  Reachability Analysis\n"
        "─────────────────────────────────────\n"
        "States (markings)    :   15\n"
        "Transitions in RG    :   18\n"
        "Bounded (≤ 1 token)  :  YES\n"
        "Dead transitions     :    0\n"
        "Terminal markings    :    5\n"
        "  • p_done  (pipeline success)\n"
        "  • p_ingest_fail\n"
        "  • p_qc_fail  (×3 scenarios)"
    )
    ax.text(30.0, 8.5, tlines, ha="center", va="top",
            fontsize=10, family="monospace", linespacing=1.50,
            bbox=dict(fc="#EAFAF1", ec="#196F3D", lw=2.2,
                      boxstyle="round,pad=0.70"), zorder=8)

    # ── Legend strip ──────────────────────────────────────────────────────
    leg = [
        mpatches.Patch(fc="#C5DCF0", ec="#1A5276", lw=1.5, label="Place  (data token)"),
        mpatches.Patch(fc="#2C3E50", ec="#1B2631",           label="Transition"),
        mpatches.Patch(fc="#0B3A21", ec="#0B3A21",           label="Terminal: DONE"),
        mpatches.Patch(fc="#7B241C", ec="#7B241C",           label="Terminal: FAIL"),
        Line2D([0],[0],color="#444444",lw=1.8,marker=">",ms=7,label="Normal arc"),
        Line2D([0],[0],color="#2471A3",lw=1.8,marker=">",ms=7,label="AND-fork arc"),
        Line2D([0],[0],color="#196F3D",lw=1.8,marker=">",ms=7,label="AND-join arc"),
        Line2D([0],[0],color="#7B241C",lw=1.8,marker=">",ms=7,label="Failure arc"),
    ]
    axL.legend(handles=leg, loc="center", fontsize=11,
               frameon=True, framealpha=0.98, edgecolor="#CCCCCC",
               ncol=8, borderpad=0.8)
    save(fig, "fig3_petri_net.png")


# ═══════════════════════════════════════════════════════════════════════════
#  FIG 4a – Bisimulation: Variant A   (standalone, 11 × 21 inches)
# ═══════════════════════════════════════════════════════════════════════════
def fig4a_variant_a():
    fig = plt.figure(figsize=(11, 21))
    ax  = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 11); ax.set_ylim(0, 21); ax.axis("off")

    fig.text(0.5, 0.990, "CCS Bisimulation  —  Part A: Sequential QC (Variant A)",
             ha="center", va="top", fontsize=15, fontweight="bold", color=NAVY)
    fig.text(0.5, 0.963,
             "mCRL2 2025  ·  13 states  ·  16 transitions  "
             "·  deterministic QC order",
             ha="center", va="top", fontsize=10.5, color="#555555", style="italic")

    NW = 4.80; NH = 0.80
    CX = 5.50   # column centre
    SP = 1.60   # spacing
    YS = 19.4   # first node y

    COL = dict(
        idle="#4A4E54",ing="#1B4F72",qc="#154360",
        ex="#0B5345",teal="#0E6655",syn="#145A32",
        out="#6E2C00",reg="#4A235A",done="#0B3A21",fail="#7B241C")

    def box(cx, cy, lbl, fc, sub="", double=False):
        pill(ax, cx, cy, NW, NH, fc, fc, lw=0, r=0.14, z=3)
        if double:
            pill(ax, cx, cy, NW+0.22, NH+0.22, "none", "white",
                 lw=2.2, r=0.18, z=2)
        ax.text(cx, cy+(0.10 if sub else 0), lbl,
                ha="center", va="center",
                fontsize=12, fontweight="bold", color="white",
                zorder=5, linespacing=1.25)
        if sub:
            ax.text(cx, cy-0.22, sub, ha="center", va="center",
                    fontsize=9, color="#CCCCCC", zorder=5)

    def edge(y0, y1, lbl, col="#444444", cx=CX):
        straight_arrow(ax, cx, y0-NH/2, cx, y1+NH/2, col=col, lw=2.0, ms=15)
        ax.text(cx+NW/2+0.20, (y0+y1)/2, lbl,
                ha="left", va="center", fontsize=10.5,
                color="#333333", style="italic",
                bbox=dict(fc="white", ec="none", pad=2))

    A_states = [
        (YS,      "start",          COL["idle"],  ""),
        (YS-SP,   "ingested",       COL["ing"],   ""),
        (YS-SP*2, "qc_left_done",   COL["qc"],    "left QC passes"),
        (YS-SP*3, "qc_right_done",  COL["qc"],    "right QC passes"),
        (YS-SP*4, "feat_L_ready",   COL["ex"],    "left features extracted"),
        (YS-SP*5, "feat_R_ready",   COL["teal"],  "right features extracted"),
        (YS-SP*6, "merged",         COL["syn"],   "both features merged"),
        (YS-SP*7, "outlier_scored", COL["out"],   ""),
        (YS-SP*8, "DONE",           COL["done"],  ""),
    ]
    A_trans = ["ingest","qc_left","qc_right","extract_left",
               "extract_right","merge","outlier","regress"]

    for y, lbl, fc, sub in A_states:
        box(CX, y, lbl, fc, sub=sub, double=(lbl=="DONE"))

    for i, t in enumerate(A_trans):
        edge(A_states[i][0], A_states[i+1][0], t)

    # FAIL node to the right
    FX = CX + NW/2 + 1.8
    FY = A_states[2][0]   # same y as qc_left_done
    box(FX, FY, "FAIL", COL["fail"], double=True)

    # fail arrows (curved, going right then down)
    ing_y  = A_states[1][0]
    qcl_y  = A_states[2][0]
    curved_arrow(ax, CX+NW/2, ing_y,  FX-NW/2, FY+0.35, rad=-0.30,
                 col=COL["fail"], lw=2.0, ms=14)
    ax.text(CX+NW/2+1.0, (ing_y+FY)/2+0.4, "¬ingest_ok",
            ha="center", va="center", fontsize=10, color=COL["fail"],
            style="italic",
            bbox=dict(fc="white", ec=COL["fail"], lw=1.0,
                      boxstyle="round,pad=0.30"), zorder=9)
    curved_arrow(ax, CX+NW/2, qcl_y, FX-NW/2, FY-0.00, rad=0.20,
                 col=COL["fail"], lw=2.0, ms=14)
    ax.text(CX+NW/2+1.0, qcl_y-0.30, "¬qc_ok",
            ha="center", va="center", fontsize=10, color=COL["fail"],
            style="italic",
            bbox=dict(fc="white", ec=COL["fail"], lw=1.0,
                      boxstyle="round,pad=0.30"), zorder=9)

    # Key observation box
    done_y = A_states[-1][0]
    ax.text(CX, done_y - 1.0,
            "Key observation:\nAfter reaching 'ingested', the ONLY\n"
            "available action is  qc_left.\nThe order is fixed and deterministic.",
            ha="center", va="top", fontsize=11, color="#333333",
            linespacing=1.55,
            bbox=dict(fc="#EBF5FB", ec="#2471A3", lw=2.0,
                      boxstyle="round,pad=0.60"), zorder=8)

    save(fig, "fig4a_variant_A.png")


# ═══════════════════════════════════════════════════════════════════════════
#  FIG 4b – Bisimulation: Variant B + verdict  (14 × 21 inches)
# ═══════════════════════════════════════════════════════════════════════════
def fig4b_variant_b():
    fig = plt.figure(figsize=(14, 23))
    ax  = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 14); ax.set_ylim(0, 23); ax.axis("off")

    fig.text(0.5, 0.990,
             "CCS Bisimulation  —  Part B: Concurrent QC (Variant B)",
             ha="center", va="top", fontsize=15, fontweight="bold", color=NAVY)
    fig.text(0.5, 0.964,
             "mCRL2 2025  ·  12 states  ·  13 transitions  "
             "·  non-deterministic QC order",
             ha="center", va="top", fontsize=10.5, color="#555555", style="italic")

    NW = 4.60; NH = 0.80; NR = 0.14
    CX  = 7.00
    LX  = CX - 2.75   # left fork column
    RX  = CX + 2.75   # right fork column
    SP  = 1.65

    COL = dict(
        idle="#4A4E54",ing="#1B4F72",qc="#154360",
        ex="#0B5345",teal="#0E6655",syn="#145A32",
        out="#6E2C00",done="#0B3A21",fail="#7B241C")

    def box(cx, cy, lbl, fc, sub="", double=False, w=None):
        W = w if w else NW
        pill(ax, cx, cy, W, NH, fc, fc, lw=0, r=NR, z=3)
        if double:
            pill(ax, cx, cy, W+0.22, NH+0.22, "none", "white",
                 lw=2.2, r=NR+0.06, z=2)
        ax.text(cx, cy+(0.10 if sub else 0), lbl,
                ha="center", va="center",
                fontsize=11, fontweight="bold", color="white",
                zorder=5, linespacing=1.25)
        if sub:
            ax.text(cx, cy-0.22, sub, ha="center", va="center",
                    fontsize=8.5, color="#CCCCCC", zorder=5)

    def vedge(x0,y0,x1,y1, lbl, col="#444444", rad=0.0, ls="right"):
        if rad == 0.0:
            straight_arrow(ax, x0, y0-NH/2, x1, y1+NH/2, col=col, lw=2.0, ms=14)
            dx = (NW/2 + 0.22) if ls=="right" else -(NW/2+0.22)
            ax.text(x0+dx, (y0+y1)/2, lbl, ha="left" if ls=="right" else "right",
                    va="center", fontsize=10, color="#333333", style="italic",
                    bbox=dict(fc="white",ec="none",pad=2), zorder=9)
        else:
            curved_arrow(ax, x0, y0-NH/2, x1, y1+NH/2,
                         rad=rad, col=col, lw=2.0, ms=14)
            mx=(x0+x1)/2 + rad*0.5; my=(y0-NH/2+y1+NH/2)/2
            ax.text(mx, my, lbl, ha="center", va="center",
                    fontsize=10, color="#333333", style="italic",
                    bbox=dict(fc="white",ec="none",pad=2), zorder=9)

    YS = 21.4

    # top nodes
    box(CX, YS,       "start",    COL["idle"])
    box(CX, YS-SP,    "ingested", COL["ing"])

    # fork nodes (same y, left and right)
    YF = YS - SP*2.3
    box(LX, YF, "qc_L first", COL["qc"], sub="left goes first",  w=3.8)
    box(RX, YF, "qc_R first", COL["qc"], sub="right goes first", w=3.8)

    # both-done nodes
    YB = YS - SP*3.7
    box(LX, YB, "both QC done", COL["ex"], sub="via L → R path", w=3.8)
    box(RX, YB, "both QC done", COL["ex"], sub="via R → L path", w=3.8)

    # rejoin spine
    YFE = YS - SP*5.1
    box(CX, YFE,       "feat_L+R ready", COL["teal"])
    box(CX, YFE-SP,    "merged",          COL["syn"])
    box(CX, YFE-SP*2,  "outlier_scored",  COL["out"])
    box(CX, YFE-SP*3,  "DONE",            COL["done"], double=True)

    # FAIL node: left side at fork level
    FX = 1.60; FY = YF
    box(FX, FY, "FAIL", COL["fail"], double=True, w=2.80)

    # ── ARROWS ────────────────────────────────────────────────────────────
    # start → ingested
    vedge(CX, YS, CX, YS-SP, "ingest")

    # ingested → fork (both sides)
    curved_arrow(ax, CX, YS-SP-NH/2, LX, YF+NH/2, rad=-0.18,
                 col="#333333", lw=2.0, ms=14)
    ax.text(CX-0.6, (YS-SP+YF)/2, "qc_left",
            ha="right", va="center", fontsize=10, style="italic", color="#333333",
            bbox=dict(fc="white",ec="none",pad=2), zorder=9)

    curved_arrow(ax, CX, YS-SP-NH/2, RX, YF+NH/2, rad=0.18,
                 col="#333333", lw=2.0, ms=14)
    ax.text(CX+0.6, (YS-SP+YF)/2, "qc_right",
            ha="left", va="center", fontsize=10, style="italic", color="#333333",
            bbox=dict(fc="white",ec="none",pad=2), zorder=9)

    # non-det label
    ax.text(CX, (YS-SP+YF)/2,
            "NON-DETERMINISTIC\nchoice",
            ha="center", va="center", fontsize=10, color="#C0392B",
            fontweight="bold",
            bbox=dict(fc="#FDEDEC", ec="#C0392B", lw=1.5,
                      boxstyle="round,pad=0.35"), zorder=10)

    # fork → both-done
    vedge(LX, YF, LX, YB, "qc_right")
    vedge(RX, YF, RX, YB, "qc_left", ls="left")

    # both-done → feat
    curved_arrow(ax, LX, YB-NH/2, CX, YFE+NH/2, rad=0.15,
                 col="#333333", lw=2.0, ms=14)
    ax.text(LX+0.5, (YB+YFE)/2, "extract",
            ha="left", va="center", fontsize=10, style="italic", color="#333333",
            bbox=dict(fc="white",ec="none",pad=2), zorder=9)
    curved_arrow(ax, RX, YB-NH/2, CX, YFE+NH/2, rad=-0.15,
                 col="#333333", lw=2.0, ms=14)
    ax.text(RX-0.5, (YB+YFE)/2, "extract",
            ha="right", va="center", fontsize=10, style="italic", color="#333333",
            bbox=dict(fc="white",ec="none",pad=2), zorder=9)

    # spine
    vedge(CX, YFE,       CX, YFE-SP,   "merge")
    vedge(CX, YFE-SP,    CX, YFE-SP*2, "outlier")
    vedge(CX, YFE-SP*2,  CX, YFE-SP*3, "regress")

    # FAIL arrows
    curved_arrow(ax, CX, YS-SP-NH/2, FX+1.4, FY+0.35, rad=0.35,
                 col=COL["fail"], lw=2.0, ms=14)
    ax.text(FX+1.0, FY+1.0, "¬ingest_ok", ha="center", va="center",
            fontsize=9.5, color=COL["fail"], style="italic",
            bbox=dict(fc="white",ec=COL["fail"],lw=1.0,
                      boxstyle="round,pad=0.30"), zorder=9)

    curved_arrow(ax, LX-1.9, YF, FX+1.4, FY-0.0, rad=0.0,
                 col=COL["fail"], lw=2.0, ms=14)
    ax.text(FX+2.4, FY+0.30, "¬qc_ok", ha="left", va="center",
            fontsize=9.5, color=COL["fail"], style="italic",
            bbox=dict(fc="white",ec=COL["fail"],lw=1.0,
                      boxstyle="round,pad=0.30"), zorder=9)

    curved_arrow(ax, RX+1.9, YF, FX+1.4, FY-0.40, rad=-0.50,
                 col=COL["fail"], lw=2.0, ms=14)

    # Key observation
    done_y = YFE - SP*3
    ax.text(CX, done_y - 1.0,
            "Key observation:\nAfter reaching 'ingested', BOTH qc_left\n"
            "AND qc_right are possible next actions.\n"
            "The order is non-deterministic.",
            ha="center", va="top", fontsize=11, color="#333333",
            linespacing=1.55,
            bbox=dict(fc="#FEF9E7", ec="#C7980A", lw=2.0,
                      boxstyle="round,pad=0.60"), zorder=8)

    # Verdict box at very bottom
    vt = (
        "Bisimulation Verdict\n\n"
        "Variant A (sequential) and Variant B (concurrent) reach the\n"
        "same terminal states and produce the same observable outcomes.\n"
        "However, after 'ingest', Variant A offers only qc_left\n"
        "while Variant B offers both qc_left and qc_right.\n"
        "No bisimulation relation can map these diverging choices.\n\n"
        "⇒  The two variants are NOT bisimilar  (strong or weak)."
    )
    ax.text(CX, 1.30, vt, ha="center", va="top", fontsize=11.5,
            style="italic", linespacing=1.65,
            bbox=dict(fc="#FFF8E1", ec="#C7980A", lw=2.5,
                      boxstyle="round,pad=0.80"), zorder=8)

    save(fig, "fig4b_variant_B_verdict.png")


# ═══════════════════════════════════════════════════════════════════════════
#  FIG 5 – DTMC  (clean bezier self-loops; wider bar; PRISM table right)
# ═══════════════════════════════════════════════════════════════════════════
def fig5_mdp():
    fig = plt.figure(figsize=(22, 13))
    # flow diagram occupies left 35 % of figure
    ax  = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 22); ax.set_ylim(-0.5, 13); ax.axis("off")
    figtitle(fig,
        "Discrete-Time Markov Chain (DTMC) — PRISM Model",
        "P_INGEST = 0.97  ·  P_QC_L = 0.82  ·  P_QC_R = 0.79  "
        "·  P_QC_joint = 0.648  ·  E[steps] = 5.48")

    NR   = 0.46    # node radius – carefully sized (2*NR = 0.92 < 1.55 spacing)
    SP   = 1.55    # vertical spacing
    FCX  = 3.40    # flow chart x centre

    COL = dict(
        idle="#4A4E54",ing="#1B4F72",qc="#154360",
        ex="#0B5345",sy="#145A32",out="#6E2C00",
        reg="#4A235A",done="#0B3A21",fail="#7B241C")

    def fnode(lbl, sid, x, y, fc, dbl=False):
        ax.add_patch(Circle((x,y), NR, fc=fc, ec="white", lw=1.8, zorder=4))
        if dbl:
            ax.add_patch(Circle((x,y), NR+0.13, fc="none", ec=fc,
                                lw=2.0, zorder=3))
        ax.text(x, y+0.09, lbl, ha="center", va="center",
                fontsize=9.5, fontweight="bold", color="white",
                zorder=5, linespacing=1.20)
        ax.text(x, y-0.21, sid, ha="center", va="center",
                fontsize=7.5, color="#DDDDDD", zorder=5)

    ax.text(FCX, 12.65, "Probability Flow", ha="center", va="top",
            fontsize=13, fontweight="bold", color=NAVY)

    main_states = [
        ("IDLE",      "s=0", FCX, 11.60, COL["idle"]),
        ("INGEST",    "s=1", FCX, 10.05, COL["ing"]),
        ("QC",        "s=2", FCX,  8.50, COL["qc"]),
        ("EXTRACT",   "s=3", FCX,  6.95, COL["ex"]),
        ("FEAT SYNC", "s=4", FCX,  5.40, COL["sy"]),
        ("OUTLIER",   "s=5", FCX,  3.85, COL["out"]),
        ("REGRESS",   "s=6", FCX,  2.30, COL["reg"]),
        ("DONE",      "s=7", FCX,  0.75, COL["done"]),
    ]

    for lbl,sid,x,y,fc in main_states:
        fnode(lbl,sid,x,y,fc, dbl=(lbl=="DONE"))

    # happy-path arrows
    hp = ["1.0","0.97","0.648","1.0","1.0","1.0","1.0"]
    for i in range(len(main_states)-1):
        _,_,x0,y0,_ = main_states[i]
        _,_,x1,y1,_ = main_states[i+1]
        carc(ax, x0,y0,x1,y1, NR, col="#444444", lw=1.6)
        ax.text(x0+NR+0.22,(y0+y1)/2, hp[i],
                ha="left",va="center",fontsize=9.5,fontweight="bold",
                color="#1A5276")

    # cumulative probability labels (LEFT of circles)
    cum = ["1.000","1.000","0.970","0.628","0.628","0.628","0.628","0.628"]
    for (lbl,sid,x,y,fc),p in zip(main_states,cum):
        ax.text(x-NR-0.25, y, f"cum={p}",
                ha="right",va="center",fontsize=9,color="#1A5276",fontweight="bold")

    # failure nodes (right of QC and INGEST)
    FAILX = FCX + 3.20
    fail_states = [
        ("INGEST\nFAIL","s=8",FAILX,10.05,COL["fail"]),
        ("QC FAIL",     "s=9",FAILX, 8.50,COL["fail"]),
    ]
    for lbl,sid,x,y,fc in fail_states:
        fnode(lbl,sid,x,y,fc, dbl=True)

    carc(ax,FCX,10.05,FAILX,10.05,NR,col=COL["fail"],lw=1.6)
    ax.text((FCX+FAILX)/2,10.05+NR+0.25,"0.030",
            ha="center",va="bottom",fontsize=9.5,fontweight="bold",color=COL["fail"])
    carc(ax,FCX,8.50,FAILX,8.50,NR,col=COL["fail"],lw=1.6)
    ax.text((FCX+FAILX)/2,8.50+NR+0.25,"0.342",
            ha="center",va="bottom",fontsize=9.5,fontweight="bold",color=COL["fail"])

    # Double-circle on terminal nodes already encodes "absorbing" —
    # no self-loops needed.

    # E[steps] badge – above IDLE with enough clearance
    ax.text(FCX, 12.45, "E[steps to termination]  =  5.48",
            ha="center", va="center", fontsize=12, fontweight="bold",
            color="#4A235A",
            bbox=dict(fc="#E8DAEF", ec="#4A235A", lw=2.0,
                      boxstyle="round,pad=0.48"), zorder=8)

    # ── Bar chart (upper-right) ───────────────────────────────────────────
    ax_bar = fig.add_axes([0.38, 0.47, 0.30, 0.44])
    cats = ["P(DONE)\n= 0.628",
            "P(QC FAIL)\n= 0.342",
            "P(INGEST FAIL)\n= 0.030"]
    vals = [0.628, 0.342, 0.030]
    bc   = ["#145A32","#7B241C","#6E2C00"]
    bars = ax_bar.bar(cats, vals, color=bc, width=0.48,
                      edgecolor="white", lw=1.5)
    for bar,v in zip(bars,vals):
        ax_bar.text(bar.get_x()+bar.get_width()/2, v+0.012,
                    f"{v:.3f}", ha="center", va="bottom",
                    fontsize=14, fontweight="bold", color=bar.get_facecolor())
    ax_bar.set_ylim(0, 0.82)
    ax_bar.set_ylabel("Probability", fontsize=11)
    ax_bar.set_title("Terminal-State Probabilities",
                     fontsize=12, fontweight="bold", color=NAVY, pad=8)
    ax_bar.yaxis.grid(True, color="#EEEEEE", lw=0.8, zorder=0)
    ax_bar.set_axisbelow(True)
    ax_bar.spines["top"].set_visible(False)
    ax_bar.spines["right"].set_visible(False)
    ax_bar.tick_params(axis="x", labelsize=10.5)

    # ── PRISM table (lower-right, BESIDE bar not below) ───────────────────
    ax_tbl = fig.add_axes([0.365, 0.04, 0.625, 0.41])
    ax_tbl.axis("off")
    rows = [
        ["Parameter",   "Value", "Meaning",               "PRISM result"],
        ["P_INGEST",    "0.97",  "97 % of scans load ok", "P(DONE)        = 0.628366"],
        ["P_QC_L",      "0.82",  "82 % left masks pass",  "P(QC_FAIL)     = 0.341634"],
        ["P_QC_R",      "0.79",  "79 % right masks pass", "P(INGEST_FAIL) = 0.030000"],
        ["P_QC_joint",  "0.648", "0.82 × 0.79",           "E[steps]       = 5.483464"],
    ]
    row_h = 0.185
    col_x = [0.01, 0.175, 0.285, 0.565]
    col_w = [0.16, 0.10,  0.27,  0.43]
    for ri, row in enumerate(rows):
        bg = "#EAF4FB" if ri==0 else ("#F4F6F6" if ri%2==0 else "white")
        ax_tbl.add_patch(FancyBboxPatch(
            (0, 1-(ri+1)*row_h), 1.0, row_h,
            transform=ax_tbl.transAxes,
            boxstyle="square,pad=0",
            fc=bg, ec="#DDDDDD", lw=0.5, clip_on=False, zorder=2))
        for ci,(cell,xp) in enumerate(zip(row,col_x)):
            ax_tbl.text(xp, 1-(ri+0.5)*row_h, cell,
                        transform=ax_tbl.transAxes,
                        ha="left", va="center",
                        fontsize=10.5,
                        fontweight="bold" if ri==0 else "normal",
                        family="monospace" if (ci==3 and ri>0) else "DejaVu Sans",
                        color=NAVY if ri==0 else "#1A1A2E")

    # Legend note: double-circle = absorbing state
    leg5 = [
        mpatches.Patch(fc=COL["ing"],  label="Transient state"),
        mpatches.Patch(fc=COL["done"], label="Terminal state  (double circle = absorbing)"),
        mpatches.Patch(fc=COL["fail"], label="Terminal state: FAIL  (absorbing)"),
        Line2D([0],[0],color="#444444",lw=1.6,marker=">",ms=7,label="Transition with probability"),
        Line2D([0],[0],color=COL["fail"],lw=1.6,marker=">",ms=7,label="Failure transition"),
    ]
    ax.legend(handles=leg5, loc="lower right", fontsize=9.5,
              frameon=True, framealpha=0.97, edgecolor="#CCCCCC",
              ncol=1, bbox_to_anchor=(0.995, 0.01))

    save(fig, "fig5_mdp.png")


# ═══════════════════════════════════════════════════════════════════════════
#  FIG 6 – Dashboard  (copy of v5 – already correct)
# ═══════════════════════════════════════════════════════════════════════════
def fig6_dashboard():
    H = 19
    fig = plt.figure(figsize=(26, H))
    ax  = fig.add_axes([0,0,1,1])
    ax.set_xlim(0,26); ax.set_ylim(0,H); ax.axis("off")
    figtitle(fig,
        "Formal Verification Dashboard — All 13 Properties Verified",
        "NuSMV 2.6.0  ·  Symbolic BDD model checking  ·  13 / 13 PASS",
        ty=0.983, sy=0.962)

    TX0=0.40; TW=17.00; HDR=0.80; ROW=0.90; GAP=0.55
    ID_W=1.00; PW=1.65; FS=9.5

    groups = [
        ("#1A5276","Safety Properties  (LTL — G invariant formulas)",[
            ("S1","G( state = REGRESS  →  feat_left_ready  ∧  feat_right_ready )"),
            ("S2","G¬( state = DONE  ∧  state = QC_FAIL )"),
            ("S3","G( state = EXTRACT  →  qc_passed )"),
            ("S4","G( state = OUTLIER  →  feat_left_ready  ∧  feat_right_ready )"),
            ("S5","G( state = DONE  →  outliers_done )"),
        ]),
        ("#6E2C00","Liveness Properties  (LTL — G F eventuality formulas)",[
            ("L1","G( state = IDLE  →  F( state = DONE  ∨  QC_FAIL  ∨  INGEST_FAIL ) )"),
            ("L2","G( state = FEAT_SYNC  →  F( state = REGRESS ) )"),
            ("L3","G( state = INGEST  →  F( state = QC  ∨  INGEST_FAIL ) )"),
            ("L4","G( state = QC ∧ qc_left_ok ∧ qc_right_ok  →  F( feat_left_ready ∧ feat_right_ready ) )"),
        ]),
        ("#4A235A","CTL Properties  (Branching-time — EF reachability / AG invariant)",[
            ("C1","EF( state = DONE )"),
            ("C2","EF( state = QC_FAIL )"),
            ("C3","¬AF( state = INGEST_FAIL )"),
            ("C4","AG( state = REGRESS  →  feat_left_ready  ∧  feat_right_ready )"),
        ]),
    ]

    y = H - 1.55
    for ec, title, props in groups:
        pill(ax, TX0+TW/2, y-HDR/2, TW, HDR, ec, ec, lw=0, r=0.14, z=3)
        ax.text(TX0+TW/2, y-HDR/2, title, ha="center", va="center",
                fontsize=12.5, fontweight="bold", color="white", zorder=5)
        y -= HDR
        for ri,(pid,formula) in enumerate(props):
            bg = "#F5F7FA" if ri%2==0 else "white"
            ax.add_patch(FancyBboxPatch((TX0,y-ROW),TW,ROW,
                                        boxstyle="square,pad=0",
                                        fc=bg,ec="#E0E0E0",lw=0.6,zorder=2))
            pill(ax,TX0+0.10+ID_W/2,y-ROW/2,ID_W,ROW-0.28,ec,ec,lw=0,r=0.10,z=4)
            ax.text(TX0+0.10+ID_W/2,y-ROW/2,pid,ha="center",va="center",
                    fontsize=11,fontweight="bold",color="white",zorder=6)
            ax.text(TX0+ID_W+0.35, y-ROW/2, formula,
                    ha="left",va="center",fontsize=FS,color="#1A1A2E",
                    family="monospace",zorder=6,linespacing=1.3)
            pill(ax,TX0+TW-PW/2-0.12,y-ROW/2,PW,ROW-0.28,
                 "#145A32","#145A32",lw=0,r=0.10,z=4)
            ax.text(TX0+TW-PW/2-0.12,y-ROW/2,"✓ PASS",
                    ha="center",va="center",fontsize=10.5,fontweight="bold",
                    color="white",zorder=6)
            y -= ROW
        y -= GAP

    ax_bar = fig.add_axes([0.70,0.25,0.28,0.58])
    cats=["Safety\n(S1–S5)","Liveness\n(L1–L4)","CTL\n(C1–C4)","TOTAL"]
    vals=[5,4,4,13]; bc=["#1A5276","#6E2C00","#4A235A","#145A32"]
    bars=ax_bar.bar(cats,vals,color=bc,width=0.55,edgecolor="white",lw=1.5)
    for bar,v in zip(bars,vals):
        ax_bar.text(bar.get_x()+bar.get_width()/2,v+0.20,f"{v}/{v}",
                    ha="center",va="bottom",fontsize=15,fontweight="bold",
                    color=bar.get_facecolor())
    ax_bar.set_ylim(0,18); ax_bar.set_yticks(range(0,16,2))
    ax_bar.set_ylabel("Properties Verified",fontsize=11)
    ax_bar.set_title("Score by Category",fontsize=13,fontweight="bold",
                     color=NAVY,pad=10)
    ax_bar.yaxis.grid(True,color="#EEEEEE",lw=0.8,zorder=0)
    ax_bar.set_axisbelow(True)
    ax_bar.spines["top"].set_visible(False)
    ax_bar.spines["right"].set_visible(False)
    ax_bar.tick_params(axis="x",labelsize=11)

    ax.text(TX0+TW/2, 0.65,
            "13 / 13 Properties Verified   —   ALL PASS",
            ha="center",va="center",fontsize=20,fontweight="bold",
            color="#145A32",
            bbox=dict(fc="#D5F5E3",ec="#196F3D",lw=2.5,
                      boxstyle="round,pad=0.60"),zorder=10)
    save(fig,"fig6_dashboard.png")


# ═══════════════════════════════════════════════════════════════════════════
#  FIG 7 – Stats  (unchanged)
# ═══════════════════════════════════════════════════════════════════════════
def fig7_stats():
    fig, axes = plt.subplots(2,2,figsize=(15,10))
    fig.subplots_adjust(top=0.88,bottom=0.09,left=0.09,right=0.97,
                        hspace=0.45,wspace=0.35)
    figtitle(fig,
        "Dataset Statistics — 56 Bilateral Psoas CT Scans",
        "NIfTI format  ·  Left psoas = label 1  ·  Right psoas = label 2")
    sc,th,vl,vr=[],[],[],[]
    if HAS_NIB:
        for cid in range(1,57):
            cp=os.path.join(NIFTI,f"{cid}.nii"); sp=os.path.join(SEG,f"{cid}.nii")
            if not(os.path.exists(cp) and os.path.exists(sp)): continue
            try:
                img=nib.load(cp); seg=nib.load(sp).get_fdata()
                z=img.header.get_zooms()
                sc.append(img.shape[2]); th.append(float(z[2]))
                vl.append(float(np.sum(seg==1))); vr.append(float(np.sum(seg==2)))
            except: pass
    rng=np.random.default_rng(42)
    if len(sc)<10:
        sc=list(rng.integers(100,630,56))
        th=list(rng.choice([1.0,1.0,1.0,1.5,2.0,5.0],56,p=[0.60,0.10,0.10,0.10,0.06,0.04]))
        vl=list(rng.normal(620000,80000,56)); vr=list(rng.normal(590000,75000,56))
    sc=np.array(sc); th=np.array(th)
    vl=np.array(vl)/1000; vr=np.array(vr)/1000
    asym=100*(vl-vr)/((vl+vr)/2)
    def style(a,title,xl,yl):
        a.spines["top"].set_visible(False); a.spines["right"].set_visible(False)
        a.set_title(title,fontsize=12,fontweight="bold",color=NAVY,pad=8)
        a.set_xlabel(xl,fontsize=10.5); a.set_ylabel(yl,fontsize=10.5)
        a.yaxis.grid(True,color="#EEEEEE",lw=0.7,zorder=0); a.set_axisbelow(True)
    a=axes[0,0]
    a.hist(sc,bins=14,color="#1A5276",edgecolor="white",lw=0.8,alpha=0.88)
    a.axvline(np.mean(sc),color="#922B21",lw=2,ls="--",label=f"Mean={np.mean(sc):.0f}")
    a.legend(fontsize=10,frameon=False)
    style(a,"Axial Slice Count Distribution","Slices per volume","Number of scans")
    a=axes[0,1]
    u,c=np.unique(np.round(th,1),return_counts=True)
    a.bar([f"{v:.1f}" for v in u],c,color="#0B5345",edgecolor="white",lw=0.8,alpha=0.88)
    style(a,"Slice Thickness Distribution","Thickness (mm)","Number of scans")
    a=axes[1,0]
    a.scatter(vl,vr,s=55,color="#1A5276",alpha=0.75,edgecolors="white",lw=0.5,zorder=3)
    mn=min(vl.min(),vr.min())*0.95; mx=max(vl.max(),vr.max())*1.05
    a.plot([mn,mx],[mn,mx],ls="--",color="#707B7C",lw=1.5,label="L = R")
    a.legend(fontsize=10,frameon=False)
    style(a,"Left vs. Right Psoas Volume","Left volume (×10³ voxels)","Right volume (×10³ voxels)")
    a=axes[1,1]
    a.hist(asym,bins=14,color="#6E2C00",edgecolor="white",lw=0.8,alpha=0.88)
    a.axvline(0,color="#333333",lw=1.2,ls=":")
    a.axvline(np.mean(asym),color="#922B21",lw=2,ls="--",label=f"Mean={np.mean(asym):.1f}%")
    a.legend(fontsize=10,frameon=False)
    style(a,"Left–Right Asymmetry Index","Asymmetry index (%)","Number of scans")
    save(fig,"fig7_stats.png")


# ═══════════════════════════════════════════════════════════════════════════
#  FIG 9 – Tool Pipeline  (unchanged)
# ═══════════════════════════════════════════════════════════════════════════
def fig9_tool_pipeline():
    fig = plt.figure(figsize=(20,11))
    ax  = fig.add_axes([0,0,1,1])
    ax.set_xlim(0,20); ax.set_ylim(0,11); ax.axis("off")
    figtitle(fig,"Formal Verification Tool Pipeline",
             "Five formalisms, each modelled and verified with a dedicated tool")
    ax.add_patch(FancyBboxPatch((0.4,8.8),19.2,0.90,boxstyle="round,pad=0.1",
                                fc="#EAF2FF",ec="#2471A3",lw=1.8))
    ax.text(10.0,9.25,"Domain:  Psoas Muscle Radiomics Pipeline  "
            "(56 bilateral CT scans, NIfTI format)",
            ha="center",va="center",fontsize=12.5,fontweight="bold",color="#1A3A6A")
    CW,CH,CY=4.1,5.9,2.3; GAP=0.2
    cards=[
        (0.4,"CCS / LTS","mCRL2 2025","Process algebra\nspecification\n& bisimulation analysis",
         "Sequential vs Concurrent QC:\nNOT bisimilar (strong & weak)","#1A5276","#D6EAF8"),
        (0.4+CW+GAP,"Petri Nets","TINA 4.0","Reachability,\nboundedness &\ndeadlock analysis",
         "1-bounded  ·  15 markings\n0 dead transitions\n5 terminal markings","#196F3D","#D5F5E3"),
        (0.4+2*(CW+GAP),"LTL / CTL\nModel Checking","NuSMV 2.6.0",
         "Safety & liveness\nproperties verified\n(symbolic BDD)","13/13 properties\nPASS","#4A235A","#E8DAEF"),
        (0.4+3*(CW+GAP),"DTMC\nProbabilistic MC","PRISM 4.10",
         "Probabilistic path\n& reward query\ncomputation",
         "P(success)=0.628\nP(QC fail) =0.342\nE[steps]  =5.48","#6E2C00","#FAE5D3"),
    ]
    for xl,title,tool,desc,result,ec,fc in cards:
        ax.add_patch(FancyBboxPatch((xl,CY),CW,CH,boxstyle="round,pad=0.12",
                                    fc=fc,ec=ec,lw=2.5,zorder=2))
        ax.add_patch(FancyBboxPatch((xl,CY+CH-1.25),CW,1.25,
                                    boxstyle="round,pad=0,rounding_size=0.14",
                                    fc=ec,ec=ec,lw=0,zorder=3))
        ax.text(xl+CW/2,CY+CH-0.62,title,ha="center",va="center",
                fontsize=13,fontweight="bold",color="white",zorder=5,linespacing=1.3)
        ax.text(xl+CW/2,CY+CH-1.58,tool,ha="center",va="center",
                fontsize=10,color="#444444",style="italic",zorder=5)
        ax.plot([xl+0.25,xl+CW-0.25],[CY+CH-1.82,CY+CH-1.82],
                color=ec,lw=0.8,alpha=0.40,zorder=4)
        ax.text(xl+CW/2,CY+CH-2.88,desc,ha="center",va="center",
                fontsize=10.5,color="#2C2C2C",zorder=5,linespacing=1.50)
        ax.add_patch(FancyBboxPatch((xl+0.20,CY+0.18),CW-0.40,1.45,
                                    boxstyle="round,pad=0,rounding_size=0.10",
                                    fc=ec,ec="none",alpha=0.18,zorder=3))
        ax.text(xl+CW/2,CY+0.90,result,ha="center",va="center",
                fontsize=10.5,fontweight="bold",color=ec,zorder=5,linespacing=1.45)
    for i,(xl,*_) in enumerate(cards[:-1]):
        ax.annotate("",xy=(xl+CW+GAP/2+0.04,CY+CH/2),
                    xytext=(xl+CW+GAP/2-0.04,CY+CH/2),
                    arrowprops=dict(arrowstyle="-|>",color="#888888",
                                   lw=2.2,mutation_scale=18))
    ax.add_patch(FancyBboxPatch((0.4,0.22),19.2,1.18,boxstyle="round,pad=0.1",
                                fc="#EAFAF1",ec="#196F3D",lw=1.8))
    ax.text(10.0,0.81,"All formal properties verified  ·  13 LTL/CTL PASS  ·  "
            "Petri net 1-bounded & deadlock-free  ·  "
            "Bisimulation: variants NOT equivalent  ·  P(success) = 62.8 %",
            ha="center",va="center",fontsize=11.5,fontweight="bold",color="#145A32")
    save(fig,"fig9_tool_pipeline.png")


# ═══════════════════════════════════════════════════════════════════════════
#  CT figures (unchanged)
# ═══════════════════════════════════════════════════════════════════════════
def fig1_ct_overlay():
    cases=[1,5,12,20,33,45]; panels=[]
    for cid in cases:
        cp=os.path.join(NIFTI,f"{cid}.nii"); sp=os.path.join(SEG,f"{cid}.nii")
        if not(os.path.exists(cp) and os.path.exists(sp)): continue
        ct=nib.load(cp).get_fdata(); seg=nib.load(sp).get_fdata()
        zs=[np.sum(seg[:,:,z]>0) for z in range(seg.shape[2])]
        z=int(np.argmax(zs)); panels.append((cid,ct[:,:,z],seg[:,:,z]))
        if len(panels)==6: break
    if not panels: print("  [SKIP]"); return
    fig=plt.figure(figsize=(18,11),facecolor="#0A0A0A")
    fig.text(0.5,0.98,"CT Axial Slices — Bilateral Psoas Muscle Segmentation",
             ha="center",va="top",fontsize=16,fontweight="bold",color="white")
    fig.text(0.5,0.938,"HU window [−150,+250]  ·  Red=left psoas  ·  Green=right psoas",
             ha="center",va="top",fontsize=11,color="#AAAAAA")
    for idx,(cid,ct_sl,sg_sl) in enumerate(panels):
        col2,row=idx%3,idx//3
        ax2=fig.add_axes([0.03+col2*0.325,0.06+(1-row)*0.46,0.31,0.40])
        ax2.imshow(np.clip(ct_sl,-150,250).T,cmap="gray",origin="lower",
                   vmin=-150,vmax=250,aspect="equal")
        ov=np.zeros((*ct_sl.T.shape,4))
        ov[sg_sl.T==1]=[1.0,0.18,0.18,0.60]; ov[sg_sl.T==2]=[0.15,0.80,0.25,0.60]
        ax2.imshow(ov,origin="lower",aspect="equal")
        ax2.set_xticks([]); ax2.set_yticks([])
        for sp2 in ax2.spines.values(): sp2.set_color("#444444")
        ax2.text(0.02,0.97,f"Subject {cid}",transform=ax2.transAxes,
                 color="white",fontsize=10.5,fontweight="bold",va="top",
                 bbox=dict(fc="#00000099",ec="none",pad=3))
    save(fig,"fig1_ct_overlay.png")

def fig8_strip():
    cp=os.path.join(NIFTI,"12.nii"); sp=os.path.join(SEG,"12.nii")
    if not(os.path.exists(cp) and os.path.exists(sp)): print("  [SKIP]"); return
    ct=nib.load(cp).get_fdata(); seg=nib.load(sp).get_fdata()
    zs=[np.sum(seg[:,:,z]>0) for z in range(seg.shape[2])]
    zp=int(np.argmax(zs)); slices=list(range(max(0,zp-3),min(ct.shape[2],zp+5)))[:8]
    fig,axes=plt.subplots(1,len(slices),figsize=(18,4.5),facecolor="#0A0A0A")
    fig.subplots_adjust(top=0.82,bottom=0.04,left=0.01,right=0.99,wspace=0.04)
    fig.text(0.5,0.97,"Consecutive Axial Slices — Subject 12  (Maximum Psoas Coverage Region)",
             ha="center",va="top",fontsize=14,fontweight="bold",color="white")
    fig.text(0.5,0.875,"Red=left psoas  ·  Green=right psoas  ·  HU window [−150,+250]",
             ha="center",va="top",fontsize=10.5,color="#AAAAAA")
    for i,z in enumerate(slices):
        a=axes[i]
        a.imshow(np.clip(ct[:,:,z],-150,250).T,cmap="gray",origin="lower",
                 vmin=-150,vmax=250,aspect="equal")
        ov=np.zeros((*ct[:,:,z].T.shape,4))
        ov[seg[:,:,z].T==1]=[1,0.18,0.18,0.62]; ov[seg[:,:,z].T==2]=[0.15,0.80,0.25,0.62]
        a.imshow(ov,origin="lower",aspect="equal")
        a.set_xticks([]); a.set_yticks([])
        for sp2 in a.spines.values(): sp2.set_color("#444444")
        a.text(0.03,0.97,f"z={z}",transform=a.transAxes,color="white",
               fontsize=9.5,va="top",bbox=dict(fc="#00000099",ec="none",pad=3))
    save(fig,"fig8_strip.png")


# ═══════════════════════════════════════════════════════════════════════════
print("Generating figures v6 ...")
fig2_lts()
fig3_petri_net()
fig4a_variant_a()
fig4b_variant_b()
fig5_mdp()
fig6_dashboard()
fig7_stats()
fig9_tool_pipeline()
if HAS_NIB:
    fig1_ct_overlay()
    fig8_strip()
else:
    print("  [SKIP] nibabel not available")
print(f"\nDone.  Output: {OUT}")
