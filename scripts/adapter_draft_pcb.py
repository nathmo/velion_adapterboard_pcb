"""Draft placement of the two adapter boards in AdapterBoards.kicad_pcb (KiCad python, pcbnew).

    kicad-cli sch export netlist AdapterBoards.kicad_sch --format kicadxml -o _netlist.xml
    "C:/Program Files/KiCad/10.0/bin/python.exe" scripts/adapter_draft_pcb.py _netlist.xml

Geometry (both boards): the adapter stands at 90 deg to the main board. KiCad top side (F) is the
outer face with the vehicle connectors; the 2x25 socket sits on the back (B, inner face, toward the
main board). Seen from outside, with the main board's component side up:
  * socket pin 1 is at the right end, pins count to the left (2.54 mm),
  * odd pins (upper row of the main board's right-angle header, 3.81 mm above its top copper) are
    above the even pins (1.27 mm above),
  * board y = 0 is the main board's top copper surface (drawn on User.Drawings).
This holds for J101 on J2 (right edge) and for J201 on J3 (left edge).
Re-running the script overwrites AdapterBoards.kicad_pcb.
"""
import os
import sys
import xml.etree.ElementTree as ET

import pcbnew

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, "Libs", "Footprints", "VELION_Adapter_Library.pretty")
PCB = os.path.join(ROOT, "AdapterBoards.kicad_pcb")
MM = pcbnew.FromMM

W, Z_TOP, Z_BOT = 104.0, 23.0, 19.0   # board width; extent above / below main board top copper
BOARDS = {  # name: (origin x, origin y of the main-board-top line, socket ref, rows)
    "TOP": (100.0, 60.0, "J101", "H101", "H102",
            [["J111", "J116", "J117", "J114", "J113"], ["J118", "J115", "J112", "J119", "J120"]],
            "VELION TOP ADAPTER - OUTPUTS - plugs on main board J2"),
    "BOTTOM": (100.0, 130.0, "J201", "H201", "H202",
               [["J214", "J215", "J211", "J212", "J221", "J220"], ["J218", "J219", "J213", "J217", "J216"]],
               "VELION BOTTOM ADAPTER - INPUTS - plugs on main board J3"),
}
SILK = {"J111": "FRONT", "J112": "REAR", "J113": "SIDE L", "J114": "SIDE R", "J115": "CARGO",
        "J116": "DISP PWR", "J117": "DISP CAN", "J118": "TELLTALE", "J119": "AUX OUT", "J120": "AUX 12V",
        "J211": "MOTOR CMD", "J212": "LIGHT CMD", "J213": "PAS", "J214": "TORQUE", "J215": "AUX IN",
        "J216": "THROTTLE", "J217": "REGEN", "J218": "BRAKE L", "J219": "BRAKE R", "J220": "SEAT",
        "J221": "TRUNK"}


def read_netlist(fn):
    t = ET.parse(fn)
    comps = {}
    for c in t.iter("comp"):
        ref = c.get("ref")
        fields = {f.get("name"): (f.text or "") for f in c.iter("field")}
        comps[ref] = dict(value=c.findtext("value"), footprint=c.findtext("footprint"),
                          uuid=c.findtext("tstamps").split()[0], fields=fields)
    pads = {}
    for n in t.iter("net"):
        for nd in n.iter("node"):
            pads[(nd.get("ref"), nd.get("pin"))] = n.get("name")
    return comps, pads


def add_footprint(board, ref, info, nets):
    lib, name = info["footprint"].split(":")
    fp = pcbnew.FootprintLoad(LIB, name)
    fp.SetFPID(pcbnew.LIB_ID(lib, name))
    fp.SetReference(ref)
    fp.SetValue(info["value"])
    fp.SetPath(pcbnew.KIID_PATH("/" + info["uuid"]))
    for k, v in info["fields"].items():
        if k == "Footprint":
            continue
        fp.SetField(k, v)
    for f in fp.GetFields():
        if f.GetName() not in ("Reference", "Value"):
            f.SetVisible(False)
            f.SetLayer(pcbnew.F_Fab)
    board.Add(fp)
    for pad in fp.Pads():
        net = nets.get((ref, pad.GetNumber()))
        if net:
            pad.SetNet(board.FindNet(net))
    return fp


def rect(board, x0, y0, x1, y1, layer, width=0.1):
    s = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_RECT)
    s.SetStart(pcbnew.VECTOR2I(MM(x0), MM(y0)))
    s.SetEnd(pcbnew.VECTOR2I(MM(x1), MM(y1)))
    s.SetLayer(layer)
    s.SetWidth(MM(width))
    board.Add(s)


def seg(board, x0, y0, x1, y1, layer, width=0.15):
    s = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(pcbnew.VECTOR2I(MM(x0), MM(y0)))
    s.SetEnd(pcbnew.VECTOR2I(MM(x1), MM(y1)))
    s.SetLayer(layer)
    s.SetWidth(MM(width))
    board.Add(s)


def text(board, s, x, y, layer, size=1.2, mirror=False):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(s)
    t.SetPosition(pcbnew.VECTOR2I(MM(x), MM(y)))
    t.SetLayer(layer)
    t.SetTextSize(pcbnew.VECTOR2I(MM(size), MM(size)))
    t.SetTextThickness(MM(size * 0.15))
    t.SetMirrored(mirror)
    board.Add(t)
    return t


def courtyard(fp):
    """Courtyard bbox (mm) of the footprint as placed."""
    sh = fp.GetCourtyard(pcbnew.F_CrtYd if not fp.IsFlipped() else pcbnew.B_CrtYd)
    bb = sh.BBox()
    return (pcbnew.ToMM(bb.GetX()), pcbnew.ToMM(bb.GetY()), pcbnew.ToMM(bb.GetRight()), pcbnew.ToMM(bb.GetBottom()))


def move_bbox_to(fp, cx, cy):
    """Move a footprint so the centre of its courtyard is at (cx, cy)."""
    x0, y0, x1, y1 = courtyard(fp)
    dx, dy = cx - (x0 + x1) / 2, cy - (y0 + y1) / 2
    p = fp.GetPosition()
    fp.SetPosition(pcbnew.VECTOR2I(p.x + MM(dx), p.y + MM(dy)))


def main(netlist):
    comps, pads = read_netlist(netlist)
    board = pcbnew.NewBoard(PCB)
    board.SetCopperLayerCount(2)
    for n in sorted(set(pads.values())):
        board.Add(pcbnew.NETINFO_ITEM(board, n))
    tb = board.GetTitleBlock()
    tb.SetTitle("VELION adapter boards (top: outputs, bottom: inputs)")
    tb.SetCompany("Katanga")
    tb.SetRevision("0.1")
    tb.SetDate("2026-12-17")
    tb.SetComment(0, "Draft: connector footprints and placement, not routed")
    fps = {}
    for ref, info in comps.items():
        if ref.startswith("#"):
            continue
        fps[ref] = add_footprint(board, ref, info, pads)

    for name, (ox, oy, sock, h1, h2, rows, title) in BOARDS.items():
        x0, x1 = ox, ox + W
        yt, yb = oy - Z_TOP, oy + Z_BOT
        rect(board, x0, yt, x1, yb, pcbnew.Edge_Cuts, 0.1)
        # main board top copper line and board thickness, for reference
        seg(board, x0, oy, x1, oy, pcbnew.Dwgs_User, 0.1)
        seg(board, x0, oy + 1.6, x1, oy + 1.6, pcbnew.Dwgs_User, 0.1)
        text(board, "main board top copper (Z=0) / bottom (Z=-1.6)", (x0 + x1) / 2, oy + 2.6, pcbnew.Dwgs_User, 0.8)
        # socket on the back: pin 1 right, odd row 3.81 above Z=0, even row 1.27 above
        s = fps[sock]
        s.SetLayerAndFlip(pcbnew.B_Cu)
        cx = (x0 + x1) / 2
        p1x = cx + 24 * 2.54 / 2
        for rot in (0, 90, 180, 270):
            s.SetOrientationDegrees(rot)
            s.SetPosition(pcbnew.VECTOR2I(0, 0))
            pp = {p.GetNumber(): p.GetPosition() for p in s.Pads()}
            d1 = pp["1"]
            d2 = pp["2"]
            d3 = pp["3"]
            ok = (abs(pcbnew.ToMM(d2.x - d1.x)) < 1e-3 and abs(pcbnew.ToMM(d2.y - d1.y) - 2.54) < 1e-3
                  and abs(pcbnew.ToMM(d3.x - d1.x) + 2.54) < 1e-3 and abs(pcbnew.ToMM(d3.y - d1.y)) < 1e-3)
            if ok:
                break
        else:
            sys.exit("no socket orientation gives pin 2 below pin 1 and pin 3 left of pin 1")
        pp1 = [p for p in s.Pads() if p.GetNumber() == "1"][0].GetPosition()
        s.SetPosition(pcbnew.VECTOR2I(MM(p1x) - pp1.x, MM(oy - 3.81) - pp1.y))
        # rows of connectors on the front, above and below the socket strip
        bands = [(yt + 2.2, oy - 6.5), (oy + 1.5, yb - 3.2)]
        for row, (ya, yb_) in zip(rows, bands):
            items = []
            for ref in row:
                fp = fps[ref]
                if fp.GetFPIDAsString().split(":")[1].startswith("JST") and "2x" not in fp.GetFPIDAsString():
                    fp.SetOrientationDegrees(90)
                bx0, by0, bx1, by1 = courtyard(fp)
                items.append((fp, bx1 - bx0, by1 - by0))
            total = sum(w for _, w, _ in items)
            gap = (W - 14.0 - total) / (len(items) - 1)
            x = x0 + 7.0
            for fp, w, h in items:
                move_bbox_to(fp, x + w / 2, (ya + yb_) / 2)
                x += w + gap
                bx0, by0, bx1, by1 = courtyard(fp)
                ref = fp.GetReference()
                text(board, f"{ref} {SILK[ref]}", (bx0 + bx1) / 2, by0 - 0.8 if (ya < oy) else by1 + 0.8,
                     pcbnew.F_SilkS, 0.9)
                fp.Reference().SetLayer(pcbnew.F_Fab)
        s.Reference().SetLayer(pcbnew.B_Fab)
        # mounting holes at the left/right ends, centred on the socket strip height
        for ref, hx in ((h1, x0 + 3.5), (h2, x1 - 3.5)):
            fps[ref].SetPosition(pcbnew.VECTOR2I(MM(hx), MM(oy - 2.54)))
            fps[ref].Reference().SetLayer(pcbnew.F_Fab)
        text(board, title, cx, yb - 1.6, pcbnew.F_SilkS, 1.0)
        tb_text = text(board, "socket pin 1 ->", p1x - 8, oy - 6.0, pcbnew.B_SilkS, 0.8, mirror=True)

    pcbnew.SaveBoard(PCB, board)
    print("saved", PCB)
    for ref in sorted(fps):
        fp = fps[ref]
        p = fp.GetPosition()
        print(ref, fp.GetValue(), "%.2f %.2f rot %d %s" % (pcbnew.ToMM(p.x), pcbnew.ToMM(p.y),
              fp.GetOrientationDegrees(), "B" if fp.IsFlipped() else "F"))
    sys.stdout.flush()
    os._exit(0)


if __name__ == "__main__":
    main(sys.argv[1])
