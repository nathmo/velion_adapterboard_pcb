"""JST JWPF top-entry headers B02B/B03B/B04B/B06B/B08B-JWPF-SK-R as simple coloured STEPs.

    python scripts/jwpf_step_model.py Libs/VELION_Adapter_Library.3dshapes

Dimensions from the JST JWPF sheet (Datasheets/JST_JWPF_B0xB-JWPF-SK-R.pdf, header page):
16.6 tall, tails 3.3 below the board, body 8.1x7 (2), 8.4x9 (3), 8.4x11 (4), 12.8x9.8 (6), 12.5x11.8 (8).
The frame matches the KiCad footprints JST_JWPF_B0xB-JWPF-SK-R_..._Vertical: pin 1 at the origin,
pins along +y (KiCad), second row at +4 mm x, the lock on the -x side, peg hole at (-1.5, ...).
Model +Y is KiCad -y, so every KiCad y is negated here.
Wall thickness, seal ring and lock shape are simplified.
"""
import os
import sys

import cadquery as cq

H = 16.6
TAIL = 3.3
PIN = 0.64
# name: (rows, per_row, body xmin, xmax, ymin, ymax in KiCad frame, peg (x, y))
PARTS = {
    "B02B": (1, 2, -5.4, 2.7, -2.5, 4.5, (-1.5, 4.05)),
    "B03B": (1, 3, -5.4, 3.0, -2.5, 6.5, (-1.5, 6.05)),
    "B04B": (1, 4, -5.4, 3.0, -2.5, 8.5, (-1.5, 8.05)),
    "B06B": (2, 3, -5.4, 7.4, -2.91, 6.9, (-1.5, 6.45)),
    "B08B": (2, 4, -5.4, 7.1, -2.91, 8.9, (-1.5, 8.45)),
}
WHITE = (0.93, 0.92, 0.86)
YELLOW = (0.95, 0.80, 0.15)
TIN = (0.80, 0.80, 0.82)


def box(x0, x1, y0, y1, z0, z1):
    """Box given in KiCad x/y (y down); converted to model frame (y up)."""
    return (cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False)
            .translate((x0, -y1, z0)))


def build(name, out_dir):
    rows, n, x0, x1, y0, y1, peg = PARTS[name]
    # shroud: body from the lock side; the lock block takes the outer 2.2 mm on -x
    lock_w = 2.2
    shell = box(x0 + lock_w, x1, y0, y1, 0.0, H)
    cav = box(x0 + lock_w + 0.9, x1 - 0.9, y0 + 0.9, y1 - 0.9, 4.0, H + 0.1)
    shell = shell.cut(cav)
    lock = box(x0, x0 + lock_w, y0 + 1.0, y1 - 1.0, 0.0, 7.5)
    ramp = box(x0 + 0.6, x0 + lock_w, y0 + 2.0, y1 - 2.0, 7.5, 13.0)
    housing = shell.union(lock).union(ramp)
    seal = box(x0 + lock_w + 0.9, x1 - 0.9, y0 + 0.9, y1 - 0.9, 4.0, 5.2)
    seal = seal.cut(box(x0 + lock_w + 1.6, x1 - 1.6, y0 + 1.6, y1 - 1.6, 3.9, 5.3))
    peg_s = (cq.Workplane("XY").workplane(offset=-1.2).center(peg[0], -peg[1]).circle(0.5).extrude(1.2))
    housing = housing.union(peg_s)
    pins = []
    for r in range(rows):
        for i in range(n):
            x, y = 4.0 * r, 2.0 * i
            pins.append(box(x - PIN / 2, x + PIN / 2, y - PIN / 2, y + PIN / 2, -TAIL, 12.0))
    assy = cq.Assembly(name=f"JST_{name}-JWPF-SK-R")
    assy.add(housing, name="housing", color=cq.Color(*WHITE))
    assy.add(seal, name="seal_holder", color=cq.Color(*YELLOW))
    for i, p in enumerate(pins):
        assy.add(p, name=f"pin_{i + 1}", color=cq.Color(*TIN))
    fn = os.path.join(out_dir, f"JST_JWPF_{name}-JWPF-SK-R.step")
    assy.save(fn, exportType="STEP")
    bb = assy.toCompound().BoundingBox()
    print(fn, "bbox x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f" % (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax))


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "Libs/VELION_Adapter_Library.3dshapes"
    os.makedirs(out, exist_ok=True)
    for k in PARTS:
        build(k, out)
