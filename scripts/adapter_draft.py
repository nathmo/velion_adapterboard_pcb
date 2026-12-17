"""Draft generator for the two VELION adapter boards (one KiCad project, one schematic sheet).

    python scripts/adapter_draft.py            # writes the symbol library and AdapterBoards.kicad_sch

TOP board    = outputs (lights, display): 2x25 socket J101 mates with main board J2 (right edge).
BOTTOM board = inputs (switches, PAS, throttle, torque): 2x25 socket J201 mates with main board J3 (left edge).
Pin functions of J2/J3 are copied from the main board netlist (velion_mainboard_pcb, dev02, 2026-12-17).
The adapter boards stand at 90 deg to the main board; their vertical 2x25 socket takes the
main board's right-angle header, so socket pin n = header pin n.

This script made the first draft. Once the schematic is edited by hand in KiCad, change the
schematic, not this script (re-running it overwrites AdapterBoards.kicad_sch).
"""
import os
import uuid

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIBNAME = "VELION_Adapter_Library"
SYMLIB = os.path.join(ROOT, "Libs", "Symbols", LIBNAME + ".kicad_sym")
SCH = os.path.join(ROOT, "AdapterBoards.kicad_sch")
ROOT_UUID = "3c0f4e8a-7b1d-4f2e-9a51-0d6b2c9e7a11"
G = 2.54

# ---------------------------------------------------------------- main board header pin functions
# None = GND; "+5V"/"+12V" = rail; other strings = signal net names (main board names, path dropped)
J2 = {1: "FrontPosLampOUT", 2: "+12V", 3: "FrontDirLampRightOUT", 4: "+5V", 5: "FrontDirLampLeftOUT",
      6: "CAN_L", 7: "PassingBeamLampOUT", 8: "CAN_H", 9: "DrivingBeamLampOUT", 10: "CAN_SHIELD",
      11: "DaytimeLampOUT", 12: "GND1", 13: "AudibleWarnOUT", 14: "POWER", 15: "Reserved3OUT", 16: "KEY",
      17: "SideMarkLampRightOUT", 18: "POWER_GND", 19: "SideDirLampRightOUT", 21: "SideMarkLampLeftOUT",
      23: "SideDirLampLeftOUT", 25: "TT-DirIndLeftOUT", 27: "TT-DrivingBeamOUT", 29: "TT-DirIndRightOUT",
      31: "CargoCompLampOUT", 33: "RearDirLampRightOUT", 35: "RearDirLampLeftOUT", 37: "StopLampOUT",
      39: "RearPosLampOUT", 41: "RearFogLampOUT", 43: "ReversingLampOUT", 45: "Rezerved1OUT",
      47: "Reserved2OUT", 49: None}
J3 = {1: "AUX_PAS_A_IN", 2: "+12V", 3: "AUX_PAS_B_IN", 4: "+5V", 5: "AUX_AN_IN", 6: "CAN_L",
      7: "TORQUE_AN_IN", 8: "CAN_H", 9: "TORQUE_PAS_B_IN", 10: "CAN_SHIELD", 11: "TORQUE_PAS_A_IN",
      12: "GND1", 13: "Assist+SW_IN", 14: "POWER", 15: "Assist-SW_IN", 16: "KEY", 17: "ForwardSW_IN",
      18: "POWER_GND", 19: "ReverseSW_IN", 21: "VehicleStartSW_IN", 23: "MappingSW_IN",
      25: "SpeedLimSW_IN", 27: "LightChangeSW_IN", 29: "DirIndSW_L_IN", 31: "DirIndSW_R_IN",
      33: "AcousticWarnSW_IN", 35: "+5V", 37: "Trunk_SW_IN", 39: "Seat_SW_IN", 41: "BreakLeft_SW_IN",
      43: "BreakRight_SW_IN", 45: "PAS_A_IN", 47: "PAS_B_IN", 49: "REGEN_AN_IN", 50: "ACCELERATOR_AN_IN"}
for j in (J2, J3):
    for n in range(20, 49, 2):
        j[n] = None
J2[50] = None

# ---------------------------------------------------------------- connectors (pin lists, pin 1 first)
# "GND", "+5V", "+12V" become power symbols, everything else a wire to the socket.
TOP = [  # ref, symbol, title, pins
    ("J111", "JST_B08B-JWPF-SK-R", "FRONT lights + horn",
     ["FrontPosLampOUT", "FrontDirLampRightOUT", "FrontDirLampLeftOUT", "PassingBeamLampOUT",
      "DrivingBeamLampOUT", "DaytimeLampOUT", "AudibleWarnOUT", "GND"]),
    ("J116", "JST_B03B-JWPF-SK-R", "DISPLAY A (power)", ["KEY", "POWER", "POWER_GND"]),
    ("J117", "JST_B03B-JWPF-SK-R", "DISPLAY B (CAN)", ["CAN_H", "CAN_L", "GND1"]),
    ("J114", "JST_B03B-JWPF-SK-R", "SIDE lamp RIGHT", ["SideMarkLampRightOUT", "SideDirLampRightOUT", "GND"]),
    ("J113", "JST_B03B-JWPF-SK-R", "SIDE lamp LEFT", ["SideMarkLampLeftOUT", "SideDirLampLeftOUT", "GND"]),
    ("J118", "JST_B04B-JWPF-SK-R", "DISPLAY telltales",
     ["TT-DirIndLeftOUT", "TT-DrivingBeamOUT", "TT-DirIndRightOUT", "GND"]),
    ("J115", "JST_B02B-JWPF-SK-R", "CARGO compartment lamp", ["CargoCompLampOUT", "GND"]),
    ("J112", "JST_B08B-JWPF-SK-R", "REAR lights",
     ["RearDirLampRightOUT", "RearDirLampLeftOUT", "StopLampOUT", "RearPosLampOUT", "RearFogLampOUT",
      "ReversingLampOUT", "Rezerved1OUT", "GND"]),
    ("J119", "JST_B03B-JWPF-SK-R", "AUX outputs (reserved)", ["Reserved3OUT", "Reserved2OUT", "GND"]),
    ("J120", "JST_B02B-JWPF-SK-R", "AUX 12 V", ["+12V", "GND"]),
]
BOTTOM = [
    ("J214", "Higo_Z609BM", "TORQUE sensor",
     ["+12V", "+5V", "TORQUE_AN_IN", "TORQUE_PAS_A_IN", "TORQUE_PAS_B_IN", "GND"]),
    ("J215", "Higo_Z609BM", "AUX sensor", ["+12V", "+5V", "AUX_AN_IN", "AUX_PAS_A_IN", "AUX_PAS_B_IN", "GND"]),
    ("J211", "Higo_Z809FM", "MOTOR commodo (DK702, Mini F)",
     ["Assist+SW_IN", "Assist-SW_IN", "ForwardSW_IN", "ReverseSW_IN", "VehicleStartSW_IN", "SpeedLimSW_IN",
      "MappingSW_IN", "GND"]),
    ("J212", "Higo_Z509BM", "LIGHT commodo (DK370)",
     ["LightChangeSW_IN", "DirIndSW_L_IN", "DirIndSW_R_IN", "AcousticWarnSW_IN", "GND"]),
    ("J221", "Higo_Z209BM", "TRUNK switch", ["Trunk_SW_IN", "GND"]),
    ("J220", "Higo_Z209BM", "SEAT switch", ["Seat_SW_IN", "GND"]),
    ("J218", "Higo_Z209BM", "BRAKE LEFT switch", ["BreakLeft_SW_IN", "GND"]),
    ("J219", "Higo_Z209BM", "BRAKE RIGHT switch", ["BreakRight_SW_IN", "GND"]),
    ("J213", "Higo_Z409BM", "PAS", ["+5V", "PAS_A_IN", "PAS_B_IN", "GND"]),
    ("J217", "Higo_Z309BM", "REGEN lever", ["+5V", "REGEN_AN_IN", "GND"]),
    ("J216", "Higo_Z309BM", "ACCELERATOR", ["+5V", "ACCELERATOR_AN_IN", "GND"]),
]

# ---------------------------------------------------------------- symbol library
HIGO_DS = {
    "Z209BM": "Datasheets/Z209BM C 04 00 0000_F02FTA177-B000_X1.pdf",
    "Z309BM": "Datasheets/Z309BM C 04 00 0000_F03FTA149-B000_X1.pdf",
    "Z409BM": "Datasheets/Z409BM C 04 00 0000_F04FTA088-00_X1.pdf",
    "Z509BM": "Datasheets/Z509BM C 04 00 0000_F05FTA222-B000_X1.pdf",
    "Z609BM": "Datasheets/Z609BM C 04 00 0000.pdf",
}
MINIB_LETTERS = {"Z209BM": "ce", "Z309BM": "abd", "Z409BM": "abce", "Z509BM": "abcde", "Z609BM": "abcdef"}
JWPF = {"B02B": (2, "1x02", "C5305323"), "B03B": (3, "1x03", "C594013"), "B04B": (4, "1x04", "C2983882"),
        "B06B": (6, "2x03", "C5305325"), "B08B": (8, "2x04", "C5305326")}
JWPF_HOUSING = {2: "02R-JWPF-VSLE-S", 3: "03R-JWPF-VSLE-S", 4: "04R-JWPF-VSLE-S", 6: "06R-JWPF-VSLE-D",
                8: "08R-JWPF-VSLE-D"}


def U():
    return str(uuid.uuid4())


def fnt(hide=False, justify=None):
    j = f" (justify {justify})" if justify else ""
    h = " (hide yes)" if hide else ""
    return f"(effects (font (size 1.27 1.27)){j}{h})"


def prop(name, value, x, y, hide=False, angle=0, justify=None):
    return f'(property "{name}" "{value}" (at {x:g} {y:g} {angle}) {fnt(hide, justify)})'


def conn_symbol(name, pins, fields, pin_names=None, right=False):
    """Box connector, pins 1..n top to bottom on the left (or on the right for the socket)."""
    n = len(pins)
    bottom = -(n - 1) * G
    w = 7.62
    x0, x1 = (-2.54, w) if not right else (-w + 2.54, 2.54)
    out = [f'(symbol "{name}" (pin_names (offset 1.016){" (hide yes)" if pin_names is None else ""}) '
           '(exclude_from_sim no) (in_bom yes) (on_board yes)']
    xm = (x0 + x1) / 2
    out.append(prop("Reference", "J", xm, G * 1.5))
    out.append(prop("Value", name, xm, bottom - G * 1.5))
    for k, v in fields.items():
        out.append(prop(k, v, 0, 0, hide=True))
    out.append(f'(symbol "{name}_0_1" (rectangle (start {x0:g} {G / 2:g}) (end {x1:g} {bottom - G / 2:g}) '
               '(stroke (width 0.254) (type default)) (fill (type background))))')
    pl = []
    for i, num in enumerate(pins):
        y = -i * G
        nm = pin_names[i] if pin_names else "~"
        if right:
            pl.append(f'(pin passive line (at {x1 + G:g} {y:g} 180) (length {G:g}) (name "{nm}" {fnt()}) '
                      f'(number "{num}" {fnt()}))')
        else:
            pl.append(f'(pin passive line (at {x0 - G:g} {y:g} 0) (length {G:g}) (name "{nm}" {fnt()}) '
                      f'(number "{num}" {fnt()}))')
    out.append(f'(symbol "{name}_1_1" ' + " ".join(pl) + ")")
    out.append("(embedded_fonts no))")
    return " ".join(out)


def hole_symbol():
    return ('(symbol "MountingHole" (pin_names (offset 1.016)) (exclude_from_sim yes) (in_bom no) (on_board yes) '
            + prop("Reference", "H", 0, 5.08) + " " + prop("Value", "MountingHole", 0, 3.175) + " "
            + prop("Footprint", f"{LIBNAME}:MountingHole_3.2mm_M3", 0, 0, hide=True) + " "
            + prop("Datasheet", "~", 0, 0, hide=True) + " "
            + prop("Description", "Mounting hole M3, no connection", 0, 0, hide=True) + " "
            + '(symbol "MountingHole_0_1" (circle (center 0 0) (radius 1.27) (stroke (width 1.27) (type default)) '
            '(fill (type none)))) (embedded_fonts no))')


def library_symbols():
    syms = {}
    for m, letters in MINIB_LETTERS.items():
        n = len(letters)
        syms[f"Higo_{m}"] = conn_symbol(f"Higo_{m}", [str(i + 1) for i in range(n)], {
            "Footprint": f"{LIBNAME}:Higo_{m}_Panel_Vertical",
            "Datasheet": HIGO_DS[m],
            "Description": f"Higo {m} C 04 00 0000, Mini B {n}-pin female panel connector, straight PCB contacts. "
                           "Pin name = contact position letter (a..f), Higo pin numbers to be confirmed",
            "Manufacturer": "Higo", "MPN": f"{m} C 04 00 0000", "Supplier": "A&C Solutions (quote S2605280)",
            "Mating cable": f"{m[:4]}BX P 00 .. (Mini B male)"}, pin_names=list(letters))
    syms["Higo_Z809FM"] = conn_symbol("Higo_Z809FM", [str(i) for i in range(1, 9)], {
        "Footprint": f"{LIBNAME}:Higo_Z809FM_Panel_Vertical",
        "Datasheet": "Datasheets/Higo_Z809FM_C_04_00_0000_product-sheet.pdf",
        "Description": "Higo Z809FM C 04 00 0000, Mini F 8-pin female panel connector, straight PCB contacts",
        "Manufacturer": "Higo", "MPN": "Z809FM C 04 00 0000", "Supplier": "A&C Solutions (quote S2605280 pos. 6)",
        "Mating cable": "Z809FX P 00 DL .. (Mini F male); Julet equivalent JL-F-Z6087BM"})
    for k, (n, geo, lcsc) in JWPF.items():
        syms[f"JST_{k}-JWPF-SK-R"] = conn_symbol(f"JST_{k}-JWPF-SK-R", [str(i) for i in range(1, n + 1)], {
            "Footprint": f"{LIBNAME}:JST_JWPF_{k}-JWPF-SK-R_{geo}_P2.00mm_Vertical",
            "Datasheet": "Datasheets/JST_JWPF_B0xB-JWPF-SK-R.pdf",
            "Description": f"JST JWPF {n}-pin top-entry waterproof header, 2.0 mm, 3 A, IPX7",
            "Manufacturer": "JST", "MPN": f"{k}-JWPF-SK-R(LF)(SN)", "LCSC": lcsc,
            "Mating plug": f"{JWPF_HOUSING[n]} + SWPR-001T-P025"})
    syms["PinSocket_2x25_P2.54mm"] = conn_symbol("PinSocket_2x25_P2.54mm", [str(i) for i in range(1, 51)], {
        "Footprint": f"{LIBNAME}:PinSocket_2x25_P2.54mm_Vertical",
        "Datasheet": "~",
        "Description": "2x25 female socket 2.54 mm, vertical THT, mates with the main board right-angle header "
                       "(socket pin n = header pin n). Pins shown in one column in number order",
        "Manufacturer": "generic", "MPN": "2.54mm 2x25P female header, 8.5 mm"}, right=True)
    syms["MountingHole"] = hole_symbol()
    return syms


def write_library(syms):
    body = "\n".join("\t" + s for s in syms.values())
    with open(SYMLIB, "w", encoding="utf-8", newline="\r\n") as f:
        f.write("(kicad_symbol_lib (version 20251024) (generator \"velion_adapter_draft\") "
                "(generator_version \"10.0\")\n" + body + "\n)\n")
    print("wrote", SYMLIB, len(syms), "symbols")


def power_symbols():
    path = r"C:/Program Files/KiCad/10.0/share/kicad/symbols/power.kicad_sym"
    if not os.path.exists(path):
        path = "/usr/share/kicad/symbols/power.kicad_sym"
    t = open(path, encoding="utf-8").read()
    res = {}
    for name in ("GND", "+5V", "+12V", "PWR_FLAG"):
        i = t.index(f'(symbol "{name}"')
        d = 0
        for j in range(i, len(t)):
            if t[j] == "(":
                d += 1
            elif t[j] == ")":
                d -= 1
                if d == 0:
                    break
        s = t[i:j + 1]
        res[name] = s.replace(f'(symbol "{name}"', f'(symbol "power:{name}"', 1)
    return res


# ---------------------------------------------------------------- schematic builder
class Sheet:
    def __init__(self):
        self.items = []
        self.pwr_n = 0
        self.flag_n = 0

    def wire(self, a, b):
        if a == b:
            return
        self.items.append(f'(wire (pts (xy {a[0]:.2f} {a[1]:.2f}) (xy {b[0]:.2f} {b[1]:.2f})) '
                          f'(stroke (width 0) (type default)) (uuid "{U()}"))')

    def junction(self, p):
        self.items.append(f'(junction (at {p[0]:.2f} {p[1]:.2f}) (diameter 0) (color 0 0 0 0) (uuid "{U()}"))')

    def nc(self, p):
        self.items.append(f'(no_connect (at {p[0]:.2f} {p[1]:.2f}) (uuid "{U()}"))')

    def label(self, name, p):
        self.items.append(f'(label "{name}" (at {p[0]:.2f} {p[1]:.2f} 0) {fnt(justify="left bottom")} (uuid "{U()}"))')

    def text(self, s, p, size=2.54, bold=False):
        b = " (bold yes)" if bold else ""
        s = s.replace('"', '\\"')
        self.items.append(f'(text "{s}" (exclude_from_sim no) (at {p[0]:.2f} {p[1]:.2f} 0) '
                          f'(effects (font (size {size} {size}){b}) (justify left bottom)) (uuid "{U()}"))')

    def symbol(self, lib_id, ref, value, at, rot, pins, fields=(), ref_at=None, val_at=None, fangle=0,
               in_bom=True, on_board=True, hide_ref=False, justify=None):
        x, y = at
        ra = ref_at or (x, y - 2.54)
        va = val_at or (x, y + 2.54)
        props = [f'(property "Reference" "{ref}" (at {ra[0]:.2f} {ra[1]:.2f} {fangle}) {fnt(hide_ref, justify)})',
                 f'(property "Value" "{value}" (at {va[0]:.2f} {va[1]:.2f} {fangle}) {fnt(False, justify)})']
        for k, v in fields:
            props.append(f'(property "{k}" "{v}" (at {x:.2f} {y:.2f} 0) {fnt(True)})')
        pins_s = " ".join(f'(pin "{p}" (uuid "{U()}"))' for p in pins)
        self.items.append(
            f'(symbol (lib_id "{lib_id}") (at {x:.2f} {y:.2f} {rot}) (unit 1) (body_style 1) '
            f'(exclude_from_sim no) (in_bom {"yes" if in_bom else "no"}) (on_board {"yes" if on_board else "no"}) '
            f'(in_pos_files yes) (dnp no) (uuid "{U()}") ' + " ".join(props) + " " + pins_s +
            f' (instances (project "AdapterBoards" (path "/{ROOT_UUID}" (reference "{ref}") (unit 1)))))')

    def power(self, name, at, rot=0):
        """Power symbol; rot 0: +V up / GND down; 90: GND right, +V left; 270: GND left, +V right."""
        self.pwr_n += 1
        ref = f"#PWR{self.pwr_n:03d}"
        x, y = at
        up = name != "GND"
        if rot == 0:
            va = (x, y - 3.81) if up else (x, y + 3.81)
            j = None
        elif rot == 90:
            va = (x - 3.81, y) if up else (x + 3.81, y)
            j = "left" if up else "right"   # justify is mirrored on 90-rotated symbols
        else:
            va = (x + 3.81, y) if up else (x - 3.81, y)
            j = "right" if up else "left"
        fangle = 90 if rot in (90, 270) else 0
        self.symbol(f"power:{name}", ref, name, at, rot, ["1"], ref_at=(x, y), val_at=va, fangle=fangle,
                    hide_ref=True, justify=j)

    def flag(self, at):
        self.flag_n += 1
        x, y = at
        self.symbol("power:PWR_FLAG", f"#FLG{self.flag_n:02d}", "PWR_FLAG", at, 0, ["1"],
                    ref_at=(x, y - 6.35), val_at=(x, y - 3.81), hide_ref=True)


def snap(v):
    return round(v / 1.27) * 1.27


def board_block(sh, X0, title, sock_ref, header, conns, syms_pins, top_note):
    """Socket at the left, GND rail, lanes, connectors stacked on the right."""
    sx, sy = X0 + 15.24, 60.96
    pin_x = sx + 7.62 + 2.54 - 2.54 + 2.54  # socket symbol body to x=sx+2.54, pin end at sx+5.08
    pin_x = sx + 5.08
    pin_y = {n: sy + (n - 1) * G for n in range(1, 51)}
    sh.text(title, (X0, 30.48), 5.0, True)
    sh.text(top_note, (X0, 38.1), 1.8)
    sh.symbol(f"{LIBNAME}:PinSocket_2x25_P2.54mm", sock_ref, f"to main board {top_note.split()[0]}",
              (sx, sy), 0, [str(i) for i in range(1, 51)],
              fields=syms_pins["PinSocket_2x25_P2.54mm"], ref_at=(sx, sy - 5.08), val_at=(sx - 7.62, sy - 7.62))
    rail_x = pin_x + 10.16
    label_x = rail_x + 2.54
    used = set()
    for _, _, _, pins in conns:
        used.update(p for p in pins if p not in ("GND", "+5V", "+12V"))
    # power + GND + NC at the socket
    gnd_pins = [n for n, f in header.items() if f is None]
    for n in gnd_pins:
        sh.wire((pin_x, pin_y[n]), (rail_x, pin_y[n]))
    gy0, gy1 = min(pin_y[n] for n in gnd_pins), max(pin_y[n] for n in gnd_pins)
    sh.wire((rail_x, gy0), (rail_x, gy1 + 5.08))
    for n in gnd_pins:
        if pin_y[n] != gy0:
            sh.junction((rail_x, pin_y[n]))
    sh.power("GND", (rail_x, gy1 + 5.08))
    for n, f in header.items():
        if f in ("+5V", "+12V"):
            sh.wire((pin_x, pin_y[n]), (pin_x + 2.54, pin_y[n]))
            sh.power(f, (pin_x + 2.54, pin_y[n]), 270)
    signals = [(n, f) for n, f in sorted(header.items()) if f not in (None, "+5V", "+12V")]
    for n, f in signals:
        if f not in used:
            sh.nc((pin_x, pin_y[n]))
    # connectors
    lanes = [f for n, f in signals if f in used]
    lane_x = {f: snap(label_x + 33.02 + i * G) for i, f in enumerate(lanes)}
    cx_pin = snap(label_x + 33.02 + len(lanes) * G + 15.24)
    cy = 46.99
    conn_pin = {}
    for ref, sym, ttl, pins in conns:
        cy = snap(cy) if abs((cy / 1.27) % 2 - 1) < 1e-6 else snap(cy) + 1.27
        sx_c = cx_pin + 5.08
        sh.text(ttl, (sx_c - 2.54, cy - 5.08), 1.8, True)
        sh.symbol(f"{LIBNAME}:{sym}", ref, sym, (sx_c, cy), 0, [str(i) for i in range(1, len(pins) + 1)],
                  fields=syms_pins[sym], ref_at=(sx_c + 12.7, cy), val_at=(sx_c + 12.7, cy + 2.54))
        for i, f in enumerate(pins):
            y = cy + i * G
            if f == "GND":
                sh.wire((cx_pin, y), (cx_pin - 2.54, y))
                sh.power("GND", (cx_pin - 2.54, y))
            elif f in ("+5V", "+12V"):
                stub = 2.54 if i == 0 else 7.62
                sh.wire((cx_pin, y), (cx_pin - stub, y))
                sh.power(f, (cx_pin - stub, y))
            else:
                conn_pin[f] = (cx_pin, y)
        cy += (len(pins) - 1) * G + 12.7
    # lanes
    for n, f in signals:
        if f not in used:
            continue
        lx = lane_x[f]
        py = pin_y[n]
        tx, ty = conn_pin[f]
        sh.wire((pin_x, py), (lx, py))
        sh.wire((lx, py), (lx, ty))
        sh.wire((lx, ty), (tx, ty))
        sh.label(f, (label_x, py))
    return cy


def field_list(sym_text):
    import re
    out = []
    for m in re.finditer(r'\(property "([^"]+)" "([^"]*)"', sym_text):
        if m.group(1) not in ("Reference", "Value"):
            out.append((m.group(1), m.group(2)))
    return out


def write_schematic(syms):
    pw = power_symbols()
    lib_syms = []
    for name, s in syms.items():
        lib_syms.append(s.replace(f'(symbol "{name}"', f'(symbol "{LIBNAME}:{name}"', 1))
    lib_syms += list(pw.values())
    fields = {name: field_list(s) for name, s in syms.items()}
    sh = Sheet()
    board_block(sh, 12.7, "TOP adapter board: OUTPUTS", "J101", J2, TOP, fields,
                "J2 (main board right edge). Lights, horn, display: JST JWPF 2.0 mm waterproof headers "
                "(Katanga standard, 02R..08R-JWPF-VSLE housings).")
    board_block(sh, 309.88, "BOTTOM adapter board: INPUTS", "J201", J3, BOTTOM, fields,
                "J3 (main board left edge). Handlebar, pedals, seat, trunk: Higo Mini B / Mini F "
                "panel connectors (A&C quote S2605280).")
    # mounting holes
    for i, (ref, x) in enumerate((("H101", 30.48), ("H102", 45.72), ("H201", 327.66), ("H202", 342.9))):
        sh.symbol(f"{LIBNAME}:MountingHole", ref, "MountingHole", (x, 330.2), 0, [],
                  fields=fields["MountingHole"], ref_at=(x + 2.54, 327.66), val_at=(x + 2.54, 332.74),
                  in_bom=False)
    # power flags
    fx, fy = 76.2, 337.82
    for k, name in enumerate(("GND", "+5V", "+12V")):
        x = fx + k * 20.32
        sh.flag((x, fy))
        sh.wire((x, fy), (x + 7.62, fy))
        sh.power(name, (x + 7.62, fy))
    sh.text("Power flags: GND, +5V and +12V come from the main board through the 2x25 sockets.", (fx - 2.54, fy - 12.7), 1.5)
    notes = [
        "DRAFT 2026-12-17. Open points:",
        "1. Higo contact positions and tail diameters are measured on the drawings (not dimensioned by Higo): "
        "see Datasheets/*_contact-positions_redline.pdf, confirmation requested.",
        "2. Mini B pin names are the contact position letters a..f; Higo pin numbering and wire colours to be "
        "matched with the cable assemblies. Mini F pin numbers are Higo's (1..8 on the drawing).",
        "3. Pin order per connector is a proposal (signals first, GND last, supply first).",
        "4. Z809FM (8-pin Mini F) is position 6 of A&C quote S2605280 but is missing from Katanga's 2026-12-17 order.",
        "5. CAN, KEY, POWER on J3 are not used on the bottom board (motor controller CAN is on main board CN2).",
    ]
    for i, s in enumerate(notes):
        sh.text(s, (12.7, 360.68 + i * 5.08), 1.8, i == 0)
    body = "\n\t".join(sh.items)
    libs = "\n\t\t".join(lib_syms)
    out = (f'(kicad_sch (version 20260306) (generator "eeschema") (generator_version "10.0") (uuid "{ROOT_UUID}") '
           '(paper "A2") (title_block (title "VELION adapter boards (top: outputs, bottom: inputs)") '
           '(date "2026-12-17") (rev "0.1") (company "Katanga") (comment 1 "Draft: connector footprints and pin mapping"))\n'
           f'\t(lib_symbols\n\t\t{libs}\n\t)\n\t{body}\n'
           '\t(sheet_instances (path "/" (page "1")))\n\t(embedded_fonts no)\n)\n')
    with open(SCH, "w", encoding="utf-8", newline="\r\n") as f:
        f.write(out)
    print("wrote", SCH, len(sh.items), "items")


if __name__ == "__main__":
    s = library_symbols()
    write_library(s)
    write_schematic(s)
