"""Policy timeline for the LIHEAP & Food Assistance project.

Top panel: 2018-2025 overview with pandemic relief and earlier key changes.
Bottom panel: Jan 2023 - Dec 2025 (the LIHEAP data window) with the 8 months
in which a new policy starts, matching Any_Policy_Change in the notebooks.
"""
import sys
from datetime import date

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.patches import ConnectionPatch, Rectangle
from matplotlib import font_manager as fm

for f in fm.findSystemFonts():
    if "/inter/" in f.lower():
        fm.fontManager.addfont(f)
mpl.rcParams.update({
    "font.family": "Inter",
    "pdf.fonttype": 42,
    "axes.edgecolor": "none",
})

BG = "#FBFAF7"
INK = "#1A1A1A"
MUTED = "#6B6B6B"
GRID = "#E6E3DC"
BLUE = "#2B78D8"
WINDOW = "#EAF0F8"      # LIHEAP data window
CHANGE = "#F4D9CE"      # policy-change month fill
CHANGE_INK = "#C0532B"


def x(y, m, d=1):
    """Decimal year for the start of a month."""
    return y + (m - 1) / 12 + (d - 1) / 365


fig = plt.figure(figsize=(14, 8.2), facecolor=BG)
fig.text(0.03, 0.955, "Eight months in the LIHEAP data bring a new policy",
         fontsize=17, fontweight="bold", color=INK)
fig.text(0.03, 0.918,
         "Policy changes affecting LIHEAP and SNAP/CalFresh in San Diego County, January 2018 – December 2025. "
         "Orange marks the 8 months in which a new policy starts (a policy ending is not counted).",
         fontsize=10, color=MUTED)

# ---------------------------------------------------------------- top panel
ax = fig.add_axes([0.03, 0.52, 0.94, 0.35], facecolor=BG)
x0, x1 = 2018, 2026
ax.set_xlim(x0, x1)
ax.set_ylim(-3.4, 7.4)
ax.set_yticks([])
ax.set_xticks(range(2018, 2027))
ax.set_xticklabels([str(y) for y in range(2018, 2026)] + [""], fontsize=10, color=INK)
ax.tick_params(axis="x", length=0, pad=4)
for yr in range(2019, 2026):
    ax.axvline(yr, color=GRID, lw=0.8, zorder=0)

# LIHEAP data window and change months
ax.axvspan(x(2023, 1), x(2026, 1), color=WINDOW, zorder=0.5, lw=0)
ax.text(x(2024, 7), 7.15, "LIHEAP data\nJan 2023 – Dec 2025", ha="center", va="top",
        fontsize=9, fontweight="bold", color="#3A5F8F")
CHANGES = [(2023, 4), (2023, 7), (2023, 9), (2023, 10), (2025, 4), (2025, 7), (2025, 10), (2025, 11)]
for (yy, mm) in CHANGES:
    ax.axvspan(x(yy, mm), x(yy, mm) + 1 / 12, color=CHANGE, zorder=0.6, lw=0)

ax.text(x0 + 0.01, 7.15, "TEMPORARY PANDEMIC RELIEF", fontsize=8.5, fontweight="bold", color="#444444", va="top")
relief = [
    ("COVID-19 Public Health Emergency", (2020, 1), (2023, 5), "Jan 2020 – May 2023"),
    ("CalFresh Emergency Allotments (extra food benefits)", (2020, 3), (2023, 3), "Mar 2020 – Mar 2023"),
    ("Pandemic SNAP waivers (work-rule limit paused)", (2020, 3), (2023, 6), "Mar 2020 – Jun 2023"),
    ("Extra federal LIHEAP funding (CARES Act, then ARPA)", (2020, 3), (2022, 9), "Mar 2020 – Sep 2022"),
    ("Ban on gas and electric shutoffs", (2020, 3), (2021, 9), "Mar 2020 – Sep 2021"),
]
for i, (lab, s, e, rng) in enumerate(relief):
    yb = 5.6 - i * 1.15
    xs, xe = x(*s), x(*e) + 1 / 12
    ax.barh(yb, xe - xs, left=xs, height=0.36, color=BLUE, zorder=2)
    ax.text(xs, yb + 0.3, lab, fontsize=9, color=INK, va="bottom")
    ax.text(xe + 0.05, yb, rng, fontsize=8, color=MUTED, va="center")

# earlier key changes on a line
ax.text(x0 + 0.01, 0.35, "EARLIER KEY CHANGES", fontsize=8.5, fontweight="bold", color="#444444", va="top")
ly = -1.9
ax.plot([x0, x(2023, 1)], [ly, ly], color=INK, lw=0.8, zorder=1)
early = [
    ((2019, 3), "SDG&E starts moving homes\nto time-of-use rates", "up"),
    ((2019, 6), "SSI recipients become\neligible for CalFresh", "down"),
    ((2021, 10), "SNAP benefits rise 21%\n(Thrifty Food Plan)", "up"),
    ((2021, 10), "Shutoff ban ends", "down"),
]
for (yy, mm), lab, side in early:
    xx = x(yy, mm)
    ax.plot(xx, ly, marker="D", ms=5, color=INK, zorder=3)
    dy = 0.55 if side == "up" else -0.55
    ax.plot([xx, xx], [ly, ly + dy * 0.6], color=INK, lw=0.7)
    ax.text(xx, ly + dy, lab, ha="center", va="bottom" if side == "up" else "top", fontsize=8.5, color=INK)

# ---------------------------------------------------------------- bottom panel
bx = fig.add_axes([0.03, 0.1, 0.94, 0.34], facecolor=BG)
z0, z1 = x(2023, 1), x(2026, 1)
bx.set_xlim(z0 - 0.02, z1 + 0.02)
bx.set_ylim(-4.9, 4.3)
bx.set_yticks([])
ticks = [x(y, m) for y in (2023, 2024, 2025) for m in (1, 4, 7, 10)] + [z1]
labels = []
for y in (2023, 2024, 2025):
    labels += [f"Jan\n{y}", "Apr", "Jul", "Oct"]
labels += [""]
bx.set_xticks(ticks)
bx.set_xticklabels(labels, fontsize=9, color=INK)
bx.tick_params(axis="x", length=0, pad=4)
for t in [x(2024, 1), x(2025, 1)]:
    bx.axvline(t, color=GRID, lw=0.8, zorder=0)
bx.axvspan(z0, z1, color=WINDOW, zorder=0.3, lw=0)
bx.text(z0 + 0.01, 4.15, "THE 8 POLICY-CHANGE MONTHS IN THE LIHEAP DATA", fontsize=8.5,
        fontweight="bold", color="#444444", va="top")

# data coverage strips
cov_y = -4.35
bx.barh(cov_y + 0.28, z1 - z0, left=z0, height=0.16, color="#7F9CC4", zorder=2)
bx.text(z0 + 0.01, cov_y + 0.45, "LIHEAP data: Jan 2023 – Dec 2025", ha="left", va="bottom", fontsize=8, color=MUTED)
bx.barh(cov_y - 0.05, x(2025, 9) - z0, left=z0, height=0.16, color="#B9B4AA", zorder=2)
bx.text(x(2025, 9) - 0.01, cov_y - 0.22, "CalFresh and food bank data: through Aug 2025", ha="right", va="top",
        fontsize=8, color=MUTED)

events = [
    ((2023, 4), "Emergency Allotments end", "CalFresh benefits drop", "up", 0),
    ((2023, 7), "SNAP work rules return", "ABAWD time limit; student\nexemptions end", "down", 0),
    ((2023, 9), "Work-rule age limit\nstarts rising", "Fiscal Responsibility Act", "up", 1),
    ((2023, 10), "Federal LIHEAP funding cut", r"\$6.1B to \$4.1B (FY2024)", "down", 1),
    ((2025, 4), "Federal LIHEAP staff\ndismissed", "FY2025 funds held to May 1", "up", 0),
    ((2025, 7), "One Big Beautiful Bill Act", "SNAP work rules to age 64;\nLIHEAP–SUA link ends", "down", 0),
    ((2025, 10), "Shutdown delays FY2026\nLIHEAP funds", "Released Nov 28", "up", 1),
    ((2025, 11), "Shutdown disrupts\nNovember CalFresh", "Benefits delayed", "down", 1),
]
line_y = 0.0
bx.plot([z0, z1], [line_y, line_y], color=INK, lw=0.8, zorder=1)
for n, ((yy, mm), head, sub, side, lvl) in enumerate(events, 1):
    xs = x(yy, mm)
    xc = xs + 1 / 24
    bx.add_patch(Rectangle((xs, -3.75), 1 / 12, 7.6, color=CHANGE, zorder=0.6, lw=0))
    bx.plot(xc, line_y, marker="o", ms=13, color=CHANGE_INK, zorder=3)
    bx.text(xc, line_y, str(n), ha="center", va="center", fontsize=8, color="white", fontweight="bold", zorder=4)
    sign = 1 if side == "up" else -1
    stem = 0.75 + (0.65 if side == "up" else 1.1) * lvl
    bx.plot([xc, xc], [sign * 0.28, sign * stem], color=CHANGE_INK, lw=0.7, zorder=2)
    # nudge the paired labels apart so they do not overlap
    dx, ha = 0, "center"
    align = {(2023, 10): ("left", -0.03), (2025, 7): ("right", 0.06), (2025, 10): ("right", 0.05),
             (2025, 11): ("right", 0.05)}
    if (yy, mm) in align:
        ha, dx = align[(yy, mm)]
    ty = sign * (stem + 0.08)
    va = "bottom" if side == "up" else "top"
    mon = date(yy, mm, 1).strftime("%b %Y")
    nsub, nh = sub.count("\n") + 1, head.count("\n") + 1
    def put(txt, off, **kw):
        bx.annotate(txt, (xc + dx, ty), xytext=(0, off), textcoords="offset points", ha=ha, **kw)
    if side == "up":
        put(sub, 0, va="bottom", fontsize=8, color=MUTED)
        put(head, 10.5 * nsub + 1, va="bottom", fontsize=9, color=INK, fontweight="semibold")
        put(mon, 10.5 * nsub + 11.5 * nh + 2, va="bottom", fontsize=8, color=CHANGE_INK, fontweight="bold")
    else:
        put(mon, 0, va="top", fontsize=8, color=CHANGE_INK, fontweight="bold")
        put(head, -11, va="top", fontsize=9, color=INK, fontweight="semibold")
        put(sub, -11 - 11.5 * nh - 1, va="top", fontsize=8, color=MUTED)

# context marker (not a policy change)
xf = x(2024, 1) + 1 / 24
bx.plot(xf, line_y, marker="D", ms=5, color="#8A8A8A", zorder=3)
bx.plot([xf, xf], [0.15, 0.6], color="#8A8A8A", lw=0.7)
bx.text(xf, 0.68, "San Diego flood\n(context, not a policy)", ha="center", va="bottom", fontsize=8, color=MUTED)

# guides from the top window to the zoom
for xv, xb in [(x(2023, 1), z0), (x(2026, 1), z1)]:
    con = ConnectionPatch(xyA=(xv, -3.4), coordsA=ax.transData, xyB=(xb, 4.3), coordsB=bx.transData,
                          color="#9DB3D1", lw=0.7, ls=(0, (3, 3)))
    fig.add_artist(con)

fig.text(0.03, 0.012,
         "A month counts as a policy change when a policy starts that was not active the month before "
         "(Any_Policy_Change in Notebook for Policy Annotations).\nSources: Policy_Changes_Inventory, "
         "Policy_Impact_Assessment and External_Factors_Log (LIHEAP & Food Assistance project).",
         fontsize=7.8, color="#8A8A8A")

out = sys.argv[1] if len(sys.argv) > 1 else "Policy_Timeline_Visualization.pdf"
fig.savefig(out, facecolor=BG)
fig.savefig(out.replace(".pdf", ".png"), dpi=110, facecolor=BG)
print("saved", out)
