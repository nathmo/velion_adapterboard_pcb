"""One-page PDF of the Higo 209BM..609BM contact positions (view on the mating face, mm),
numbers only, for Higo to confirm.

    python scripts/higo_contact_positions.py [out.pdf]

Positions as in scripts/higo_step_model.py: PCD 4.00, 60 deg pitch, keyway on +Y.
Angle measured from +Y (keyway), clockwise, seen on the mating face.
"""
import math, os, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Arc, Circle, FancyArrowPatch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "Datasheets", "Higo_Z209BM-Z609BM_contact-positions.pdf")

PCD, HOLE, INSERT, TAIL_D, TAIL_L = 4.00, 0.80, 5.95, 1.00, 3.20
KEY_W, KEY_DEPTH = 1.10, 0.70
ANGLE = {"a": 300, "b": 60, "c": 120, "d": 180, "e": 240}
VARIANTS = [("209BM", "F02FTA177-B000", "ce"), ("309BM", "F03FTA149-B000", "abd"),
            ("409BM", "F04FTA088-00", "abce"), ("509BM", "F05FTA222-B000", "abcde"),
            ("609BM", "", "abcdef")]
BLUE = "#1f4fbf"


def pos(p):
    if p == "f":
        return 0.0, 0.0
    t = math.radians(ANGLE[p])
    return PCD / 2 * math.sin(t), PCD / 2 * math.cos(t)


def view(ax, name, pn, pins):
    ax.set_aspect("equal")
    ax.set_xlim(-4.6, 4.6)
    ax.set_ylim(-4.2, 4.9)
    ax.axis("off")
    r = INSERT / 2
    half = math.degrees(math.asin(KEY_W / 2 / r))
    ax.add_patch(Arc((0, 0), INSERT, INSERT, theta1=90 + half, theta2=450 - half, lw=1.0, color="k"))
    yk = math.sqrt(r * r - (KEY_W / 2) ** 2)
    ax.plot([-KEY_W / 2, -KEY_W / 2, KEY_W / 2, KEY_W / 2], [yk, r - KEY_DEPTH, r - KEY_DEPTH, yk], lw=1.0, color="k")
    ax.plot([-3.6, 3.6], [0, 0], color="0.45", lw=0.5, ls=(0, (8, 2, 1, 2)))
    ax.plot([0, 0], [-3.6, 3.6], color="0.45", lw=0.5, ls=(0, (8, 2, 1, 2)))
    ax.add_patch(Circle((0, 0), PCD / 2, fill=False, ls="--", lw=0.7, color=BLUE))
    # 0 deg mark and clockwise direction
    ax.text(0, 3.75, "0°", ha="center", va="bottom", fontsize=7, color=BLUE)
    ax.add_patch(FancyArrowPatch((0.35, 3.55), (1.75, 3.1), connectionstyle="arc3,rad=-0.15",
                                 arrowstyle="-|>", mutation_scale=7, lw=0.6, color=BLUE))
    # axis triad, bottom right
    ax.annotate("", xy=(4.4, -3.9), xytext=(3.4, -3.9), arrowprops=dict(arrowstyle="-|>", lw=0.6, color="k"))
    ax.annotate("", xy=(3.4, -2.9), xytext=(3.4, -3.9), arrowprops=dict(arrowstyle="-|>", lw=0.6, color="k"))
    ax.text(4.45, -3.9, "X", fontsize=7, va="center")
    ax.text(3.4, -2.75, "Y", fontsize=7, ha="center", va="bottom")
    for p in pins:
        x, y = pos(p)
        if p != "f":
            ax.plot([0, x], [0, y], color=BLUE, lw=0.4)
            t = math.radians(ANGLE[p])
            ax.plot([x, 3.05 * math.sin(t)], [y, 3.05 * math.cos(t)], color=BLUE, lw=0.4, ls=":")
            ax.text(3.5 * math.sin(t), 3.5 * math.cos(t), f"{ANGLE[p]}°", ha="center", va="center", fontsize=7.5, color=BLUE)
            lx, ly = 1.25 * math.sin(t), 1.25 * math.cos(t)
            lx, ly = (lx + 0.45 * math.cos(t), ly - 0.45 * math.sin(t))
        else:
            lx, ly = 0.0, 0.62
        ax.add_patch(Circle((x, y), HOLE / 2, fc="#dde6fb", ec=BLUE, lw=0.8, zorder=3))
        ax.text(lx, ly, p, fontsize=8, color="#c0392b", ha="center", va="center", zorder=4)
    # PCD and hole leaders
    ax.annotate(f"PCD Ø{PCD:.2f}", xy=(-1.0, math.sqrt(3)), xytext=(-4.5, 3.6), fontsize=7.5, color=BLUE,
                va="center", arrowprops=dict(arrowstyle="-", lw=0.5, color=BLUE))
    p = next(q for q in "edcf" if q in pins)
    x, y = pos(p)
    ax.annotate(f"{len(pins)} × Ø{HOLE:.2f}", xy=(x - 0.2, y - 0.35), xytext=(-4.5, -3.9), fontsize=7.5, color=BLUE,
                va="center", arrowprops=dict(arrowstyle="-", lw=0.5, color=BLUE))
    ax.text(0, 4.85, name + (f"   {pn}" if pn else ""), ha="center", va="top", fontsize=9, weight="bold")


def table(ax, pins):
    ax.axis("off")
    rows = [["pos.", "X", "Y", "angle", "pin"]]
    for p in pins:
        x, y = pos(p)
        rows.append([p, f"{x:+.2f}", f"{y:+.2f}", "—" if p == "f" else f"{ANGLE[p]}°", ""])
    h = 0.11 * len(rows)
    t = ax.table(cellText=rows, cellLoc="center", colWidths=[0.13, 0.22, 0.22, 0.22, 0.21],
                 bbox=[0, 1 - h, 1, h])
    t.auto_set_font_size(False)
    t.set_fontsize(8)
    for (r, c), cell in t.get_celld().items():
        cell.set_linewidth(0.4)
        if r == 0:
            cell.set_facecolor("#eef2fb")
    for i, s in enumerate((f"PCD Ø{PCD:.2f}", f"contact Ø{HOLE:.2f}", f"tail Ø{TAIL_D:.2f} × {TAIL_L:.2f}")):
        ax.text(0, 1 - h - 0.09 - 0.085 * i, s, ha="left", va="top", fontsize=8, transform=ax.transAxes)


def main():
    fig = plt.figure(figsize=(11.69, 8.27))
    fig.text(0.5, 0.955, "Higo 209BM – 609BM panel: contact positions, view on mating face, mm",
             ha="center", fontsize=12, weight="bold")
    for i, (name, pn, pins) in enumerate(VARIANTS):
        row, col = divmod(i, 3)
        x0 = 0.004 + col * 0.33 + (0.165 if row else 0)
        y0 = 0.50 - row * 0.47
        view(fig.add_axes([x0, y0, 0.185, 0.42]), name, pn, pins)
        table(fig.add_axes([x0 + 0.19, y0 + 0.03, 0.135, 0.33]), pins)
    fig.savefig(OUT)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
