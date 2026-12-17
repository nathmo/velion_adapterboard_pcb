"""Write the Higo panel-connector footprints into Libs/Footprints/VELION_Adapter_Library.pretty and
point every footprint of the library at its STEP in Libs/VELION_Adapter_Library.3dshapes.

    python scripts/make_footprints.py

Higo Mini B Z209BM..Z609BM: contact positions as in scripts/higo_step_model.py (PCD 4.00, 60 deg
pitch, keyway on top), tails estimated at 1.0 mm -> 1.2 mm drill, 1.7 mm pad. Pad n is the n-th
occupied position in a..f order; the pin name is the position letter (Higo pin numbers not known yet).
Higo Mini F Z809FM: 1.60 mm grid measured on the product sheet, tails 0.6 mm -> 0.9 mm drill, 1.3 mm pad,
pad number = Higo contact number.
All views are on the mating face = PCB top (the connector stands on the top side).
"""
import math
import os
import re
import uuid

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, "Libs", "Footprints", "VELION_Adapter_Library.pretty")
MODEL_DIR = "${KIPRJMOD}/Libs/VELION_Adapter_Library.3dshapes"

R3 = math.sqrt(3)
MINIB_POS = {"a": (-R3, 1.0), "b": (R3, 1.0), "c": (R3, -1.0), "d": (0.0, -2.0), "e": (-R3, -1.0), "f": (0.0, 0.0)}
MINIB = {
    "Z209BM": ("ce", "red", "F02FTA177-B000"),
    "Z309BM": ("abd", "yellow", "F03FTA149-B000"),
    "Z409BM": ("abce", "blue", "F04FTA088-00"),
    "Z509BM": ("abcde", "green", "F05FTA222-B000"),
    "Z609BM": ("abcdef", "purple", ""),
}
P = 1.60
MINIF_POS = {1: (-P / 2, P), 7: (P / 2, P), 2: (-P, 0), 8: (0, 0), 6: (P, 0), 3: (-P, -P), 4: (0, -P), 5: (P, -P)}


def u():
    return str(uuid.uuid4())


def head(name, descr, tags):
    return [
        f'(footprint "{name}"',
        '\t(version 20241229)',
        '\t(generator "velion_make_footprints")',
        '\t(layer "F.Cu")',
        f'\t(descr "{descr}")',
        f'\t(tags "{tags}")',
        f'\t(property "Reference" "J**" (at 0 -7.2 0) (layer "F.SilkS") (uuid "{u()}")',
        '\t\t(effects (font (size 1 1) (thickness 0.15))))',
        f'\t(property "Value" "{name}" (at 0 7.4 0) (layer "F.Fab") (uuid "{u()}")',
        '\t\t(effects (font (size 1 1) (thickness 0.15))))',
        f'\t(property "Datasheet" "" (at 0 0 0) (layer "F.Fab") (hide yes) (uuid "{u()}")',
        '\t\t(effects (font (size 1.27 1.27) (thickness 0.15))))',
        f'\t(property "Description" "{descr}" (at 0 0 0) (layer "F.Fab") (hide yes) (uuid "{u()}")',
        '\t\t(effects (font (size 1.27 1.27) (thickness 0.15))))',
        '\t(attr through_hole)',
    ]


def circle(cx, cy, r, layer, width):
    return (f'\t(fp_circle (center {cx:.4f} {cy:.4f}) (end {cx + r:.4f} {cy:.4f}) '
            f'(stroke (width {width}) (type solid)) (fill no) (layer "{layer}") (uuid "{u()}"))')


def line(x0, y0, x1, y1, layer, width):
    return (f'\t(fp_line (start {x0:.4f} {y0:.4f}) (end {x1:.4f} {y1:.4f}) '
            f'(stroke (width {width}) (type solid)) (layer "{layer}") (uuid "{u()}"))')


def poly(pts, layer, width):
    xy = " ".join(f"(xy {x:.4f} {y:.4f})" for x, y in pts)
    return f'\t(fp_poly (pts {xy}) (stroke (width {width}) (type solid)) (fill no) (layer "{layer}") (uuid "{u()}"))'


def text(s, x, y, layer, size=0.8):
    return (f'\t(fp_text user "{s}" (at {x:.3f} {y:.3f} 0) (layer "{layer}") (uuid "{u()}")\n'
            f'\t\t(effects (font (size {size} {size}) (thickness {size * 0.15:.3f}))))')


def pad(num, x, y, drill, size, first):
    # all pads round: the 2.0 mm (Mini B) / 1.6 mm (Mini F) spacing leaves no room for a square pad 1
    shape, rr = "circle", ""
    return (f'\t(pad "{num}" thru_hole {shape} (at {x:.4f} {y:.4f}) (size {size} {size}) (drill {drill}) '
            f'(layers "*.Cu" "*.Mask"){rr} (remove_unused_layers no) (uuid "{u()}"))')


def model(name, z=0.0):
    return (f'\t(model "{MODEL_DIR}/{name}.step"\n\t\t(offset (xyz 0 0 {z}))\n'
            '\t\t(scale (xyz 1 1 1))\n\t\t(rotate (xyz 0 0 0)))')


def minib(name):
    letters, colour, dwg = MINIB[name]
    fp = f"Higo_{name}_Panel_Vertical"
    descr = (f"Higo {name} C 04 00 0000 Mini B {len(letters)}-pin female panel connector, {colour} housing, "
             f"straight PCB contacts {dwg}; PCD 4.00, positions {letters} (pad n = n-th letter), tail 1.0 estimated")
    out = head(fp, descr, f"Higo Mini B {name} panel e-bike connector")
    # body O10.40 flange, O9.0 nose, thread M8
    out += [circle(0, 0, 5.20, "F.Fab", 0.1), circle(0, 0, 4.0, "F.Fab", 0.1),
            circle(0, 0, 5.35, "F.SilkS", 0.12), circle(0, 0, 5.75, "F.CrtYd", 0.05)]
    # keyway marker on top (KiCad -y)
    out += [poly([(-0.55, -5.6), (0.55, -5.6), (0, -4.9)], "F.SilkS", 0.12),
            line(-0.55, -4.0, -0.55, -3.3, "F.Fab", 0.1), line(0.55, -4.0, 0.55, -3.3, "F.Fab", 0.1),
            line(-0.55, -3.3, 0.55, -3.3, "F.Fab", 0.1), text("${REFERENCE}", 0, 0, "F.Fab", 1.0)]
    for i, L in enumerate(letters):
        x, y = MINIB_POS[L]
        out.append(pad(i + 1, x, -y, 1.2, 1.65, i == 0))
    x1, y1 = MINIB_POS[letters[0]]
    r = math.hypot(x1, y1) or 1.0
    out.append(circle(x1 * 1.0 + x1 / r * 1.45, -(y1 + y1 / r * 1.45), 0.2, "F.SilkS", 0.3))
    out.append(model(f"Higo_{name}"))
    out.append(")")
    return fp, out


def minif():
    fp = "Higo_Z809FM_Panel_Vertical"
    descr = ("Higo Z809FM C 04 00 0000 Mini F 8-pin female panel connector, straight PCB contacts; "
             "1.60 mm grid measured on the product sheet, tail 0.6 estimated, pad number = Higo contact number")
    out = head(fp, descr, "Higo Mini F Z809FM panel e-bike connector 8 pin")
    h, t, s = 4.85, 2.5, 1.08
    outline = [(-h, h), (h, h), (h, -s), (t, -h), (-t, -h), (-h, -s), (-h, h)]
    out.append(poly(outline, "F.Fab", 0.1))
    g = 0.15
    hs = h + g
    out.append(poly([(-hs, hs), (hs, hs), (hs, -s - 0.06), (t + 0.06, -hs), (-t - 0.06, -hs), (-hs, -s - 0.06), (-hs, hs)],
                    "F.SilkS", 0.12))
    c = h + 0.5
    out.append(poly([(-c, -c), (c, -c), (c, c), (-c, c), (-c, -c)], "F.CrtYd", 0.05))
    out.append(text("${REFERENCE}", 0, 3.6, "F.Fab", 0.8))
    out.append(text("1", -2.0, -2.6, "F.SilkS", 0.8))
    for n in (1, 2, 3, 4, 5, 6, 7, 8):
        x, y = MINIF_POS[n]
        out.append(pad(n, x, -y, 0.9, 1.3, n == 1))
    out.append(model("Higo_Z809FM"))
    out.append(")")
    return fp, out


def write(fp, lines):
    with open(os.path.join(LIB, fp + ".kicad_mod"), "w", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    print("wrote", fp)


STOCK_MODELS = {  # stock footprint -> model file in the project 3dshapes
    "JST_JWPF_B02B-JWPF-SK-R_1x02_P2.00mm_Vertical": "JST_JWPF_B02B-JWPF-SK-R",
    "JST_JWPF_B03B-JWPF-SK-R_1x03_P2.00mm_Vertical": "JST_JWPF_B03B-JWPF-SK-R",
    "JST_JWPF_B04B-JWPF-SK-R_1x04_P2.00mm_Vertical": "JST_JWPF_B04B-JWPF-SK-R",
    "JST_JWPF_B06B-JWPF-SK-R_2x03_P2.00mm_Vertical": "JST_JWPF_B06B-JWPF-SK-R",
    "JST_JWPF_B08B-JWPF-SK-R_2x04_P2.00mm_Vertical": "JST_JWPF_B08B-JWPF-SK-R",
    "PinSocket_2x25_P2.54mm_Vertical": "PinSocket_2x25_P2.54mm_Vertical",
}


def repoint():
    for fp, mdl in STOCK_MODELS.items():
        fn = os.path.join(LIB, fp + ".kicad_mod")
        t = open(fn, encoding="utf-8").read()
        t2 = re.sub(r'\(model "[^"]*"', f'(model "{MODEL_DIR}/{mdl}.step"', t)
        if t2 != t:
            open(fn, "w", encoding="utf-8", newline="\n").write(t2)
            print("model path ->", fp)


if __name__ == "__main__":
    for name in MINIB:
        write(*minib(name))
    write(*minif())
    repoint()
