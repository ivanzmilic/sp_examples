"""
Compact stacked-panel figure of method performance across optical depths.
Each panel = one optical depth; within a panel: x = wavelength points, height = r.
White dashed lines mark r = 0.5..0.9 (clipped to the filled area);
a thin black dashed line marks the r = 1 ceiling in every panel.
Sized for a single journal column - adjust `figsize`/font sizes to taste.
"""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
from matplotlib.lines import Line2D

# ------------------------------------------------------------------ data
predictions = {
    "Stokes I": {
        10:  [0.77990198135376, 0.889110147953033, 0.886031270027161, 0.592823684215546, 0.414756953716278],
        20:  [0.846280097961426, 0.928128778934479, 0.890592932701111, 0.685333967208862, 0.482083022594452],
        43:  [0.842499, 0.926382, 0.897902, 0.723173, 0.540791],
        156: [0.852941, 0.932402, 0.900622, 0.711605, 0.525901],
    },
    "Hybrid": {
        10:  [0.791401743888855, 0.889851748943329, 0.897599279880524, 0.604872822761536, 0.426952391862869],
        20:  [0.872602820396423, 0.938647985458374, 0.901325345039368, 0.680835068225861, 0.418401390314102],
        43:  [0.86302, 0.936217, 0.909091, 0.74727, 0.551724],
        156: [0.878979, 0.940845, 0.915262, 0.788209, 0.618682],
    },
}

# ------------------------------------------------------------------ config
WLS       = [10, 20, 43, 156]
TAU       = [r"$\tau{=}10^{0}$", r"$\tau{=}10^{-1}$", r"$\tau{=}10^{-2}$",
             r"$\tau{=}10^{-3}$", r"$\tau{=}10^{-4}$"]      # index 0..4 -> depth 0..4
R_FLOOR   = 0.40                                            # bottom of each panel
R_CEIL    = 1.00                                            # top of each panel (black dashed line)
R_LEVELS  = [0.5, 0.6, 0.7, 0.8, 0.9]                       # white dashed gridlines
R_TICKS   = [0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]                  # numbers shown once, on the bottom panel
SCALE     = 1.00                                            # r -> y amplitude
GAP       = 0.12                                            # blank space between panels
PANEL_H   = SCALE * (R_CEIL - R_FLOOR)
OFFSET    = PANEL_H + GAP                                   # vertical step per panel
COLORS    = plt.cm.viridis(np.linspace(0.15, 0.62, 5))      # dark enough that white lines read on all panels
OUT       = "tracking_performance_nlambda_tau"

plt.rcParams.update({"font.size": 9})
xpos = np.arange(len(WLS))

def y_of(r, base):
    return base + SCALE * (np.asarray(r) - R_FLOOR)

fig, ax = plt.subplots(figsize=(3.9, 6.2))

for k in range(5):                                  # k=0 bottom (tau=1) .. k=4 top (tau=1e-4)
    base = k * OFFSET
    yH = y_of([predictions["Hybrid"][w][k]   for w in WLS], base)
    yI = y_of([predictions["Stokes I"][w][k] for w in WLS], base)
    top_curve = max(predictions["Hybrid"][w][k] for w in WLS)

    # full-panel colored background (solid, so white lines read across the WHOLE panel)
    panel_bg = Polygon([(xpos[0], base), (xpos[-1], base),
                        (xpos[-1], base + PANEL_H), (xpos[0], base + PANEL_H)],
                       closed=True, facecolor=COLORS[k], edgecolor="none",
                       alpha=0.55, zorder=0)
    ax.add_patch(panel_bg)

    # subtle darker overlay under the Hybrid curve, to still read the achieved area
    verts = [(xpos[0], base)] + list(zip(xpos, yH)) + [(xpos[-1], base)]
    shelf = Polygon(verts, closed=True, facecolor=COLORS[k], edgecolor="none",
                    linewidth=0, alpha=0.55, zorder=1)
    ax.add_patch(shelf)

    ax.plot([xpos[0], xpos[-1]], [base, base], color="white", lw=0.8, alpha=0.6,
            zorder=2)                                                      # r = R_FLOOR baseline

    for L in R_LEVELS:                                                     # white dashed r-levels
        ln, = ax.plot([xpos[0], xpos[-1]], [y_of(L, base)] * 2,
                      color="white", lw=1.2, ls=(0, (4, 3)), alpha=1.0, zorder=2)
        ln.set_clip_path(panel_bg)

    ax.plot([xpos[0], xpos[-1]], [y_of(R_CEIL, base)] * 2,                 # black dashed r = 1
            color="black", lw=0.8, ls=(0, (5, 3)))

    ax.plot(xpos, yH, color="0.10", lw=1.4)                               # Hybrid
    ax.plot(xpos, yH, "o", color="0.10", ms=3.4)
    ax.plot(xpos, yI, color="0.10", lw=1.2, ls=(0, (3, 2)))               # Stokes I
    ax.plot(xpos, yI, "s", color="0.10", ms=3.0, mfc="white")

    ax.text(xpos[-1] + 0.10, y_of(R_CEIL, base) - PANEL_H * 0.5, TAU[k],  # depth label, right side (vertical)
            ha="left", va="center", rotation=90, fontsize=9,
            fontweight="bold", color="0.15")

    if k < 10:                                                            # r numbers, bottom panel only
        for v in R_TICKS:
            ax.text(xpos[0] - 0.12, y_of(v, base), f"{v:.1f}",
                    ha="right", va="center", fontsize=7.5, color="0.35")

# shared wavelength axis at the bottom
for xp, w in zip(xpos, WLS):
    ax.text(xp, -0.12, f"{w}", ha="center", va="top", fontsize=9)
ax.text((len(WLS) - 1) / 2, -0.34, "# of wavelength points", ha="center", va="top",
        fontsize=9, color="0.35")

# input legend, in the empty headroom of the top panel
leg = [Line2D([0], [0], color="0.10", lw=1.5, marker="o", ms=3.6, label="Hybrid (I+V)"),
       Line2D([0], [0], color="0.10", lw=1.2, ls=(0, (3, 2)), marker="s", ms=3.2,
              mfc="white", label="Stokes I")]
ax.legend(handles=leg, loc="center left",
          bbox_to_anchor=(0.0, 4 * OFFSET + PANEL_H * 0.66), bbox_transform=ax.transData,
          fontsize=8, framealpha=0.9, handlelength=2.0, borderpad=0.4)

ax.set_xticks([]); ax.set_yticks([])
for s in ax.spines.values():
    s.set_visible(False)
ax.set_xlim(-0.55, 3.7)
ax.set_ylim(-0.42, 4 * OFFSET + PANEL_H + 0.08)

fig.tight_layout()
fig.savefig(OUT+'.png', dpi=300, bbox_inches="tight")
fig.savefig(OUT+'.pdf', dpi=300, bbox_inches="tight")
