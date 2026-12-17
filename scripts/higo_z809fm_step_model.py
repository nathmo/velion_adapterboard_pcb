"""Higo Z809FM C 04 00 0000 (Mini F, 8-pin, female, panel mount, straight PCB contacts) as a coloured STEP.

    python scripts/higo_z809fm_step_model.py Libs/VELION_Adapter_Library.3dshapes

Dimensions from the Higo product sheet (Datasheets/Higo_Z809FM_C_04_00_0000_product-sheet.pdf):
9.7 x 9.7 face, 11.2 long, tails 2.3 +/- 0.3 out of the rear face. Contact positions were measured
on the drawing (about 21 px/mm): 1.60 mm grid, contact 8 on the body centre, top row (1, 7) shifted
by half a pitch. See Datasheets/Higo_Z809FM_contact-positions_redline.pdf.

Origin: contact 8 on the rear seating face (the face that sits on the PCB); +Z toward the mating face;
+Y toward the chamfered top (contacts 1 and 7). Model +Y is KiCad -y, so the footprint uses (x, -y).

Not dimensioned on the sheet (estimated): flange thickness 1.05, body inset 0.5, cavity depth,
insert recess, contact and tail diameter 0.6.
"""
import os
import sys

import cadquery as cq

PITCH = 1.60
CONTACTS = {  # number: (x, y) seen on the mating face, y up
    1: (-PITCH / 2, PITCH), 7: (PITCH / 2, PITCH),
    2: (-PITCH, 0.0), 8: (0.0, 0.0), 6: (PITCH, 0.0),
    3: (-PITCH, -PITCH), 4: (0.0, -PITCH), 5: (PITCH, -PITCH),
}

HALF = 4.85          # 9.7 / 2
TOP_HALF = 2.50      # half width of the flat top
SIDE_TOP = 1.08      # y where the vertical sides end and the chamfers start
CORNER_R = 1.30
L_TOTAL = 11.2
FLANGE_T = 1.05
BODY_INSET = 0.50
CAVITY_INSET = 1.30  # from the outer outline
CAVITY_DEPTH = 6.0
INSERT_INSET = 2.20
INSERT_RECESS = 0.5
HOLE_D = 0.60
TAIL_D = 0.60
TAIL_L = 2.30

BLACK = (0.08, 0.08, 0.08)
GREY = (0.25, 0.25, 0.25)
GOLD = (0.86, 0.69, 0.27)


def profile(inset):
    """House-shaped outline (chamfered top, rounded corners) shrunk by inset."""
    h = HALF
    pts = [(-h, -h), (h, -h), (h, SIDE_TOP), (TOP_HALF, h), (-TOP_HALF, h), (-h, SIDE_TOP)]
    r = max(CORNER_R - inset, 0.3)
    wp = cq.Workplane("XY").polyline(pts).close()
    return wp.offset2D(-(inset + r), "intersection").offset2D(r, "arc")


def prism(inset, z0, z1):
    return profile(inset).extrude(z1 - z0).translate((0, 0, z0))


def build(out_dir):
    flange = prism(0.0, 0.0, FLANGE_T)
    body = prism(BODY_INSET, FLANGE_T, L_TOTAL)
    housing = flange.union(body)
    cavity = prism(CAVITY_INSET, L_TOTAL - CAVITY_DEPTH, L_TOTAL + 0.1)
    housing = housing.cut(cavity)
    insert = prism(INSERT_INSET, L_TOTAL - CAVITY_DEPTH, L_TOTAL - INSERT_RECESS)
    for x, y in CONTACTS.values():
        hole = (cq.Workplane("XY").workplane(offset=L_TOTAL - CAVITY_DEPTH + 1.0).center(x, y)
                .circle(HOLE_D / 2).extrude(CAVITY_DEPTH))
        insert = insert.cut(hole)
    contacts = []
    for x, y in CONTACTS.values():
        c = (cq.Workplane("XY").workplane(offset=-TAIL_L).center(x, y).circle(TAIL_D / 2)
             .extrude(TAIL_L + L_TOTAL - CAVITY_DEPTH + 0.9))
        contacts.append(c)
    assy = cq.Assembly(name="Higo_Z809FM")
    assy.add(housing, name="housing", color=cq.Color(*BLACK))
    assy.add(insert, name="insert", color=cq.Color(*GREY))
    for n, c in zip(CONTACTS, contacts):
        assy.add(c, name=f"contact_{n}", color=cq.Color(*GOLD))
    os.makedirs(out_dir, exist_ok=True)
    fn = os.path.join(out_dir, "Higo_Z809FM.step")
    assy.save(fn, exportType="STEP")
    bb = assy.toCompound().BoundingBox()
    print(fn, "bbox x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f" % (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax))


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else "Libs/VELION_Adapter_Library.3dshapes")
