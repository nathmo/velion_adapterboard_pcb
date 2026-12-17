"""Redline of the Higo Z809FM product sheet: a blue note on the drawing plus a contact-layout detail page
(positions measured on the drawing), for Higo / A&C to confirm.

    python scripts/higo_z809fm_redline.py
    -> Datasheets/Higo_Z809FM_contact-positions_redline.pdf

Needs PyMuPDF and matplotlib. Positions as in scripts/higo_z809fm_step_model.py and the footprint.
"""
import io
import os

import matplotlib
import pymupdf

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle, Polygon  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "Datasheets", "Higo_Z809FM_C_04_00_0000_product-sheet.pdf")
OUT = os.path.join(ROOT, "Datasheets", "Higo_Z809FM_contact-positions_redline.pdf")
BLUE = "#1f4fbf"
P = 1.60
POS = {1: (-P / 2, P), 7: (P / 2, P), 2: (-P, 0.0), 8: (0.0, 0.0), 6: (P, 0.0),
       3: (-P, -P), 4: (0.0, -P), 5: (P, -P)}
H, TOP, SIDE = 4.85, 2.50, 1.08


def dim(ax, a, b, txt, off, horiz=True):
    (x0, y0), (x1, y1) = a, b
    if horiz:
        y = y0 + off
        ax.plot([x0, x0], [y0, y], color=BLUE, lw=0.4)
        ax.plot([x1, x1], [y1, y], color=BLUE, lw=0.4)
        ax.annotate("", xy=(x0, y), xytext=(x1, y), arrowprops=dict(arrowstyle="<|-|>", lw=0.6, color=BLUE,
                                                                    mutation_scale=7))
        ax.text((x0 + x1) / 2, y + (0.12 if off > 0 else -0.12), txt, color=BLUE, fontsize=8, ha="center",
                va="bottom" if off > 0 else "top")
    else:
        x = x0 + off
        ax.plot([x0, x], [y0, y0], color=BLUE, lw=0.4)
        ax.plot([x1, x], [y1, y1], color=BLUE, lw=0.4)
        ax.annotate("", xy=(x, y0), xytext=(x, y1), arrowprops=dict(arrowstyle="<|-|>", lw=0.6, color=BLUE,
                                                                    mutation_scale=7))
        ax.text(x + (0.12 if off > 0 else -0.12), (y0 + y1) / 2, txt, color=BLUE, fontsize=8,
                ha="left" if off > 0 else "right", va="center", rotation=90)


def detail_page():
    fig = plt.figure(figsize=(11.0, 8.5))
    fig.text(0.04, 0.95, "Higo Z809FM C 04 00 0000 (Mini F, 8-pin, female, panel, straight PCB contacts)",
             fontsize=13, weight="bold")
    fig.text(0.04, 0.915, "DETAIL - CONTACT LAYOUT (added by customer, VELION / Katanga, 2026-12-17). "
             "View on mating face = view on PCB top, mm.", fontsize=10, color=BLUE)
    ax = fig.add_axes([0.04, 0.12, 0.55, 0.76])
    ax.set_aspect("equal")
    ax.set_xlim(-7.2, 7.2)
    ax.set_ylim(-7.0, 7.2)
    ax.axis("off")
    outline = [(-H, -H), (H, -H), (H, SIDE), (TOP, H), (-TOP, H), (-H, SIDE)]
    ax.add_patch(Polygon(outline, closed=True, fill=False, lw=1.0, ec="k"))
    ax.plot([-6, 6], [0, 0], color="0.5", lw=0.5, ls=(0, (8, 2, 1, 2)))
    ax.plot([0, 0], [-6, 6], color="0.5", lw=0.5, ls=(0, (8, 2, 1, 2)))
    for n, (x, y) in POS.items():
        ax.add_patch(Circle((x, y), 0.30, fc="#dde6fb", ec=BLUE, lw=0.8, zorder=3))
        ax.text(x - 0.42, y + 0.36, str(n), fontsize=9, color="#c0392b", ha="center", va="center", zorder=4)
    dim(ax, (-P, -P), (0, -P), "1.60", -3.9)
    dim(ax, (0, -P), (P, -P), "1.60", -3.9)
    dim(ax, (-P / 2, P), (P / 2, P), "1.60", 3.0)
    dim(ax, (-H, -H), (H, -H), "9.70 (sheet)", -1.3)
    dim(ax, (P, -P), (P, 0), "1.60", 4.2, horiz=False)
    dim(ax, (P, 0), (P / 2, P), "1.60", 4.9, horiz=False)
    dim(ax, (-H, -H), (-H, H), "9.70 (sheet)", -1.0, horiz=False)
    ax.annotate("contact 8 on the body centre", xy=(0.15, -0.15), xytext=(2.2, -5.6), fontsize=8, color=BLUE,
                arrowprops=dict(arrowstyle="-", lw=0.5, color=BLUE))
    ax.annotate("chamfered top: 5.0 flat (scaled)", xy=(0, H), xytext=(-6.8, 6.4), fontsize=8, color=BLUE,
                arrowprops=dict(arrowstyle="-", lw=0.5, color=BLUE))
    ax.text(5.6, -6.6, "X", fontsize=8)
    ax.text(-6.9, 6.9, "Y", fontsize=8)
    # table
    tx = fig.add_axes([0.63, 0.47, 0.33, 0.40])
    tx.axis("off")
    rows = [["contact", "X", "Y"]] + [[str(n), f"{POS[n][0]:+.2f}", f"{POS[n][1]:+.2f}"] for n in range(1, 9)]
    t = tx.table(cellText=rows, cellLoc="center", colWidths=[0.3, 0.35, 0.35], bbox=[0, 0, 1, 1])
    t.auto_set_font_size(False)
    t.set_fontsize(9)
    for (r, c), cell in t.get_celld().items():
        cell.set_linewidth(0.4)
        if r == 0:
            cell.set_facecolor("#eef2fb")
    notes = [
        "Measured on the product-sheet drawing (about 21 px/mm),",
        "not dimensioned by Higo: grid 1.60, top row (1, 7) shifted",
        "by half a pitch, contact 8 on the body centre.",
        "Tails 2.3 +/- 0.3 out of the rear face (sheet),",
        "tail diameter about 0.6 (scaled).",
        "Our PCB footprint: 0.9 mm drill, 1.3 mm pad.",
        "",
        "Q1  Please confirm the X/Y position of each contact",
        "      and the tolerance on true position.",
        "Q2  Please confirm the tail diameter and the",
        "      recommended PCB hole.",
        "Q3  Is the numbering on the sheet seen on the",
        "      mating face (as assumed here)?",
        "Q4  Does the rear flange seat directly on the PCB?",
    ]
    for i, s in enumerate(notes):
        fig.text(0.63, 0.42 - i * 0.026, s, fontsize=8.5, color=BLUE if s.lstrip().startswith("Q") or s.startswith("      ") else "k")
    buf = io.BytesIO()
    fig.savefig(buf, format="pdf")
    plt.close(fig)
    return pymupdf.open("pdf", buf.getvalue())


def main():
    src = pymupdf.open(SRC)
    out = pymupdf.open()
    out.insert_pdf(src, from_page=0, to_page=0)
    page = out[0]
    # blue note under the front view (drawing image bbox 309.75,218.09 - 575.35,416.52; front view ends y~344)
    r = pymupdf.Rect(330, 356, 515, 386)
    page.draw_rect(r, color=(0.12, 0.31, 0.75), width=0.6)
    for i, s in enumerate(("Contact positions (added by customer): 1.60 grid,",
                           "contact 8 on the body centre, contacts 1 and 7 shifted 0.80.",
                           "Positions, questions: page 2.")):
        page.insert_text((334, 365 + i * 8), s, fontsize=6.5, color=(0.12, 0.31, 0.75))
    page.draw_line((360, 356), (362, 346), color=(0.12, 0.31, 0.75), width=0.5)
    out.insert_pdf(detail_page())
    out.insert_pdf(src, from_page=1, to_page=len(src) - 1)
    out.save(OUT, garbage=3, deflate=True)
    print("wrote", OUT, len(out), "pages")


if __name__ == "__main__":
    main()
