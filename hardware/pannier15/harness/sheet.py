#!/usr/bin/env python3
"""Draw the one-page harness sheet for quotes: harness-sheet.pdf, harness-sheet.png and wire-list.csv.

    python3 -I sheet.py            needs chromium and pdftoppm

The nets below are the only copy the sheet and the wire list are drawn from. check() compares them with
../WIRING.csv and with the carrier's harness, panel and cue pinouts (../../carrier/schematic.py), so a
change in either stops the drawing.
"""
import csv
import html
import re
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REV, DATE = "A, for quotes", "2026-12-23"
JACKET, TRACKER, BATTERY, TAIL = 160, 110, 90, 60          # mm, from WIRING.csv
TOL_J, TOL = 3, 5

INK = {"red": "#d0202a", "green": "#1f8f45", "blue": "#1f5fc4", "brown": "#7a4a21", "grey": "#80858a", "pink": "#ec6fa6",
       "white": "#ffffff", "yellow": "#f2c200", "black": "#111111"}

# Core colour: tracker end (plug, pin), battery ends [(plug, pin)], what it carries. Pin 0 of TH1 is a leg, either way round.
CORES = {
    "red": (("P1", 8), [("P6", "red")], "Battery + (through F1)"),
    "green": (("P1", 3), [("P6", "black")], "Battery −"),
    "brown": (("P2", 3), [("P5", 1)], "Panel B +"),
    "blue": (("P1", 7), [("P5", 3), ("TH1", 0), ("P7", 1)], "Ground"),
    "grey": (("P1", 5), [("TH1", 0)], "Thermistor"),
    "pink": (("P3", 2), [("P7", 2)], "3.3 V"),
    "white": (("P1", 1), [("P7", 3)], "Data"),
    "yellow": (("P1", 4), [("P7", 4)], "Clock"),
}
TAILS = {"red": (("P2", 1), ("P4", 1), "Panel A +"), "black": (("P2", 2), ("P4", 3), "Panel A −")}
SPLICED = {"P2", "P3", "P7"}                                # JST SH: contacts take 28 to 32 AWG, the cores are 26


def check():
    rows = {(r["core"][:4], r["colour"]): r for r in csv.DictReader((HERE.parent / "WIRING.csv").open())}
    name = {"P1": "JST-PH 8", "P2": "JST-SH 3", "P3": "JST-SH 4", "P7": "JST-SH 4", "P5": "Far panel lead", "P6": "Battery lead", "TH1": "thermistor"}
    for i, colour in enumerate(("red", "green", "blue", "brown", "grey", "pink", "white", "yellow"), 1):
        r, (a, ends, _) = rows[str(i), colour], CORES[colour]
        assert r["awg"] == "26" and r["tracker_end"].startswith(name[a[0]]) and f"pin {a[1]}" in r["tracker_end"], (colour, r)
        for plug, pin in ends:
            want = name[plug] + ("" if plug == "TH1" else r".*? pin %s\b" % {"red": 1, "black": 2}.get(pin, pin))
            assert re.search(want, r["battery_end"], re.I), (colour, plug, pin, r)
        assert len(ends) == len(re.findall("lead pin|plug pin|thermistor", r["battery_end"])), (colour, r)
    for colour, (a, b, _) in TAILS.items():
        r = rows["tail", colour]
        assert r["core"] == f"tail {TAIL} mm" and f"pin {a[1]} " in r["tracker_end"] and f"pin {b[1]} " in r["battery_end"], r
    text = (HERE.parent / "WIRING.csv").read_text()
    assert f"{JACKET} mm of jacket then {TRACKER} mm of loose cores at the tracker end and {BATTERY} mm" in text
    board = (HERE.parents[1] / "carrier/schematic.py").read_text()
    assert "j[1, 2, 3, 4, 5, 6, 7, 8] += EXT_SDA, BAT_PACK, GND, EXT_SCL, TS, int_raw, GND, BAT_PACK" in board
    spec = (HERE.parents[1] / "carrier/SPEC.md").read_text()
    assert "1 = panel A +, 2 = GND, 3 = panel B +" in spec and "| GND, EXT_3V3, EXT_SDA, EXT_SCL |" in spec


def wire_list():
    """Each row is one finished run between two plugs, or one leg of the blue join."""
    out = []
    for colour, (a, ends, use) in CORES.items():
        for plug, pin in ends:
            notes = []
            if a[0] in SPLICED:
                notes.append(f"28 AWG lead spliced on at {a[0]}")
            if plug == "P6" and pin == "red":
                notes.append("F1 in line at the battery end")
            if plug in SPLICED:
                notes.append(f"28 AWG lead spliced on at {plug}")
            if len(ends) > 1:
                notes.append("one join feeds P5 and TH1 and P7")
            out.append([colour, 26, use, *a, plug, "either leg" if plug == "TH1" else f"mates pack's {pin} wire" if plug == "P6" else pin,
                        TRACKER + JACKET + BATTERY, "; ".join(notes)])
    for colour, (a, b, use) in TAILS.items():
        out.append([colour, 28, use, *a, *b, TAIL, "outside the cable, tracker end only"])
    return ["colour", "awg", "carries", "from", "from_pin", "to", "to_pin", "length_mm", "notes"], out


# ------------------------------------------------------------------ drawing
W, H = 1568, 548
X0, X1 = 590, 978                                           # ends of the jacket
LX, RX = 262, 1296                                          # wire side of the plugs, left and right
ORDER = ("red", "green", "brown", "blue", "grey", "pink", "white", "yellow")
CY = {c: 180 + 13 * i for i, c in enumerate(ORDER)}
PITCH = 19


def t(x, y, s, size=12, anchor="start", weight=400, fill="#111"):
    return f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" fill="{fill}">{html.escape(str(s))}</text>'


def wire(d, colour):
    return f'<path d="{d}" fill="none" stroke="#111" stroke-width="4.6"/><path d="{d}" fill="none" stroke="{INK[colour]}" stroke-width="3"/>'


def curve(x0, y0, x1, y1):
    m = (x0 + x1) / 2
    return f"M{x0} {y0}C{m} {y0} {m} {y1} {x1} {y1}"


def dim(x0, x1, y, label, up):
    s = "".join(f'<path d="M{x} {y - 6}V{u}" stroke="#555" stroke-width=".8"/>' for x, u in zip((x0, x1), up))
    s += f'<path d="M{x0} {y}H{x1}" stroke="#111" marker-start="url(#a)" marker-end="url(#a)"/>'
    w = 7.4 * len(label) + 12
    return s + f'<rect x="{(x0 + x1) / 2 - w / 2}" y="{y - 10}" width="{w}" height="20" fill="#fff"/>' + t((x0 + x1) / 2, y + 5, label, 14, "middle", 700)


def plug(ref, title, sub, y, pins, left):
    """pins: [(label, colour or None)]. Returns svg and the y of each pin."""
    w, h = 74, PITCH * len(pins) + 6
    x = LX - w if left else RX
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="#f3f3f0" stroke="#111" stroke-width="1.4"/>'
    at = {}
    for i, (label, colour) in enumerate(pins):
        yy = y + 3 + PITCH * (i + .5)
        at[label] = yy
        s += t(LX - 8 if left else RX + 8, yy + 4, label if colour else f"{label} empty", 12, "end" if left else "start", 700 if colour else 400, "#111" if colour else "#777")
    tx, a = (x - 10, "end") if left else (x + w + 10, "start")
    s += t(tx, y + 15, ref, 16, a, 700)
    for i, line in enumerate((title, *sub)):
        s += t(tx, y + 32 + 15 * i, line, 12, a, 600 if i == 0 else 400)
    return s, at


def drawing():
    s = '<defs><marker id="a" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="9" markerHeight="9" orient="auto-start-reverse"><path d="M0 1.5L10 5L0 8.5z"/></marker></defs>'
    s += t(LX - 74, 20, "TRACKER END", 14, "middle", 700) + t(RX + 74, 20, "BATTERY END", 14, "middle", 700) + t((X0 + X1) / 2, 20, "NOT TO SCALE. Pins are listed to show wiring, not as a view of the plug.", 12, "middle")
    boxes, L, R = "", {}, {}
    for ref, title, sub, y, pins in (
            ("P1", "JST PHR-8", ("Mates carrier J13",), 40, [(8, "red"), (7, "blue"), (6, None), (5, "grey"), (4, "yellow"), (3, "green"), (2, None), (1, "white")]),
            ("P3", "JST SHR-04V-S-B", ("Mates carrier J12", "Label it CUE R"), 212, [(1, None), (2, "pink"), (3, None), (4, None)]),
            ("P2", "JST SHR-03V-S-B", ("Mates carrier J6",), 306, [(3, "brown"), (2, "black"), (1, "red")]),
            ("P4", "3-way, male pins", ("Mates JST PHR-3", "Label it PANEL A"), 402, [(3, "black"), (2, None), (1, "red")])):
        b, L[ref] = plug(ref, title, sub, y, pins, True)
        boxes += b
    for ref, title, sub, y, pins in (
            ("P6", "2-way, male pins", ("Mates battery's plug", "SEE HOLD 1"), 40, [("red", "red"), ("black", "green")]),
            ("P5", "3-way, male pins", ("Mates JST PHR-3", "Label it PANEL B"), 126, [(1, "brown"), (2, None), (3, "blue")]),
            ("P7", "JST SHR-04V-S-B", ("Mates cue board", "Label it CUE"), 306, [(1, "blue"), (2, "pink"), (3, "white"), (4, "yellow")])):
        b, R[ref] = plug(ref, title, sub, y, pins, False)
        boxes += b
    ty = 238
    boxes += f'<rect x="{RX}" y="{ty}" width="30" height="24" rx="12" fill="#f3f3f0" stroke="#111" stroke-width="1.4"/>' + t(RX + 84, ty + 6, "TH1", 16, "start", 700) + \
        t(RX + 84, ty + 23, "10K thermistor", 12, "start", 600) + t(RX + 84, ty + 38, "Bead at 90 mm")
    leg = {"blue": ty + 6, "grey": ty + 18}

    w = ""
    sx = X1 + 92                                             # the blue join
    for c in ORDER:
        (p, pin), ends, _ = CORES[c]
        w += wire(curve(X0, CY[c], LX, L[p][pin]), c)
        if p in SPLICED:
            w += splice(X0, CY[c], LX, L[p][pin], .62)
        for p, pin in ends:
            y = leg[c] if p == "TH1" else R[p][pin]
            if c == "blue":
                w += wire(f"M{X1} {CY[c]}H{sx}", c) + wire(curve(sx, CY[c], RX, y), c)
            elif c == "red":                                 # level through the fuse
                w += wire(curve(X1, CY[c], RX - 96, y) + f"H{RX}", c)
            else:
                w += wire(curve(X1, CY[c], RX, y), c)
            if p == "P7" and c != "blue":
                w += splice(X1, CY[c], RX, y, .55)
    y = CY["blue"]
    w += f'<circle cx="{sx}" cy="{y}" r="6.5" fill="#111"/>'
    fy = R["P6"]["red"]
    w += f'<rect x="{RX - 92}" y="{fy - 8}" width="44" height="16" rx="3" fill="#fff" stroke="#111" stroke-width="1.6"/>' + t(RX - 70, fy + 4.5, "F1", 12, "middle", 700)
    for c, (a, b, _) in TAILS.items():
        ya, yb = L["P2"][a[1]], L["P4"][b[1]]
        k = 62 if c == "red" else 104
        w += wire(f"M{LX} {ya}C{LX + k} {ya} {LX + k} {yb} {LX} {yb}", c)
    s += w + boxes
    s += f'<rect x="{X0}" y="{CY["red"] - 13}" width="{X1 - X0}" height="{13 * 7 + 26}" rx="8" fill="#2b2e31"/>'
    s += t((X0 + X1) / 2, 211, "W1  igus CF98.PLUS.01.08", 17, "middle", 700, "#fff") + t((X0 + X1) / 2, 232, "8 cores × 26 AWG, 6.5 mm across at most", 13, "middle", 400, "#fff") + \
        t((X0 + X1) / 2, 251, "Keep the jacket bare. A seal grips it.", 13, "middle", 400, "#fff")
    for c in ORDER:
        for x, a in ((X0 - 8, "end"), (X1 + 8, "start")):
            wd = 6.6 * len(c) + 4
            s += f'<rect x="{x - wd if a == "end" else x}" y="{CY[c] - 6}" width="{wd}" height="12" fill="#fff"/>' + t(x - 2 if a == "end" else x + 2, CY[c] + 4, c, 11.5, a, 600)
    foot = CY["yellow"] + 13
    s += dim(LX, X0, 508, f"{TRACKER} ± {TOL}", (410, foot)) + dim(X0, X1, 508, f"{JACKET} ± {TOL_J}", (foot, foot)) + dim(X1, RX, 508, f"{BATTERY} ± {TOL}", (foot, 390))
    s += t(X0, 536, "X", 14, "middle", 700) + t(X1, 536, "Y", 14, "middle", 700)
    s += t((LX + X0) / 2, 536, "X to the front of P1, P2 and P3", 12, "middle") + t((X1 + RX) / 2, 536, "Y to the front of P5, P6, P7 and the tip of TH1", 12, "middle")
    s += t(LX + 98, 396, f"Tail {TAIL} ± {TOL}, front of P2", 12, "start", 700) + t(LX + 98, 412, "to front of P4. 28 AWG.", 12, "start", 700)
    s += '<circle cx="612" cy="352" r="6.5" fill="#111"/>' + t(628, 356, "Blue join: one core to three leads (P5, TH1 and P7)", 12.5)
    s += '<rect x="606" y="372" width="12" height="12" fill="#fff" stroke="#111" stroke-width="1.8"/>' + t(628, 383, "Splice: 26 AWG core to a 28 AWG lead of the same colour", 12.5)
    s += t(606, 412, "Blue and green must NOT be joined in the harness.", 12.5, "start", 700)
    s += t(606, 431, "Lines that cross without a dot are not joined.", 12.5)
    return f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}" xmlns="http://www.w3.org/2000/svg">{s}</svg>'


def splice(x0, y0, x1, y1, u):
    m = (x0 + x1) / 2
    b = lambda p0, p1, p2, p3: (1 - u) ** 3 * p0 + 3 * u * (1 - u) ** 2 * p1 + 3 * u * u * (1 - u) * p2 + u ** 3 * p3
    return f'<rect x="{b(x0, m, m, x1) - 6:.1f}" y="{b(y0, y0, y1, y1) - 6:.1f}" width="12" height="12" fill="#fff" stroke="#111" stroke-width="1.8"/>'


def table(head, rows, cls=""):
    return f'<table class="{cls}"><tr>' + "".join(f"<th>{h}</th>" for h in head) + "</tr>" + \
        "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</table>"


PARTS = [
    ("W1", 1, "igus CF98.PLUS.01.08, 0.36 m", "8 × 26 AWG, outdoor and moving use, 6.0 to 6.5 mm across, bend radius 26 mm or less, these eight colours"),
    ("P1", 1, "JST PHR-8, contacts SPH-002T-P0.5S × 6", "None"),
    ("P2", 1, "JST SHR-03V-S-B, contacts SSH-003T-P0.2-H × 3", "None"),
    ("P3, P7", 2, "JST SHR-04V-S-B, contacts SSH-003T-P0.2-H × 1 and 4", "None"),
    ("P4, P5", 2, "2.0 mm PH-style in-line housing with male pins, 3-way", "Any that mates with JST PHR-3. Tell us the part"),
    ("P6", 1, "2.0 mm PH-style in-line housing with male pins, 2-way", "Any that mates with JST PHR-2. Tell us the part"),
    ("F1", 1, "Littelfuse 0251002.MXL, 2 A, axial", "Same rating and size (2.8 × 7.1 mm)"),
    ("TH1", 1, "Adafruit 372, 10K at 25 °C, B 3950, 1 %", "Same values, insulated leads, bead 3.5 mm or less"),
]
TESTS = [
    ("P1-8", "P6 red", "Through F1"), ("P1-3", "P6 black", ""), ("P1-7", "P5-3 and P7-1", ""), ("P2-3", "P5-1", ""), ("P3-2", "P7-2", ""),
    ("P1-1", "P7-3", ""), ("P1-4", "P7-4", ""), ("P2-1", "P4-1", ""), ("P2-2", "P4-3", ""), ("P1-5", "P1-7", "About 10K at 25 °C, not a short"),
]
NOTES = [
    "Dimensions in mm. X and Y are the cut ends of the jacket. All lengths are measured with the leads straight.",
    "Pin numbers are JST's own. No. 1 is marked on the SH housings. On P4 and P5, pin 1 is the pin that meets No. 1 of a JST PHR-3.",
    "Crimp the 26 AWG cores straight into P1. JST SH contacts take 28 to 32 AWG only, so splice 28 AWG leads on for P2, P3 and P7.",
    "Leads to P4, P5, P6 and TH1 may be spliced or crimped. Leads to P6 are 26 AWG or thicker.",
    "Cover every splice and F1 with adhesive heat-shrink. Keep each 4 mm across or less, and stagger them. They must fit in a small pod.",
    "Put nothing on the jacket: no label, tape or heat-shrink. Put labels on the leads, within 30 mm of the plug.",
    "Workmanship to IPC/WHMA-A-620 Class 2. All circuits are under 10 V DC and 2 A.",
]
HOLDS = [
    "<b>Battery polarity.</b> P6 is set by the battery's wire colours, not by pin number. We will send a photo of the battery's plug.",
    "<b>Fuse rating.</b> 2 A is our proposal. We will confirm it.",
    "<b>Lengths.</b> We are fitting a hand-made sample first and may change them.",
    "<b>Cable.</b> Tell us the measured diameter and core colours before cutting. Stop if a colour differs.",
]
ASKS = [
    "Price for <b>3 samples</b>, and for <b>22</b> after we approve them.",
    "Which parts can you not source, and what would you use instead? Please change nothing without our written approval.",
    "Lead time, tooling or setup charges, and shipping.",
    "Is the test on this sheet included, for every harness?",
]

CSS = """@page{size:17in 11in;margin:0}*{box-sizing:border-box}body{margin:0;font:12px/1.32 'Liberation Sans',Arial,sans-serif;color:#111;-webkit-print-color-adjust:exact}
.p{width:1632px;height:1055px;padding:22px 32px 0;overflow:hidden}svg{display:block;font-family:'Liberation Sans',Arial,sans-serif}
.t{display:flex;justify-content:space-between;align-items:flex-end;border-bottom:2px solid #111;padding-bottom:6px;margin-bottom:4px}h1{font-size:23px;margin:0}.t div{font-size:13px;text-align:right}
.t div:first-child{text-align:left}.g{display:grid;grid-template-columns:560px 1fr 408px;gap:22px;border-top:2px solid #111;padding-top:8px}h2{font-size:13.5px;margin:0 0 4px}h2:not(:first-child){margin-top:9px}
table{border-collapse:collapse;width:100%}td,th{border:1px solid #999;padding:2px 5px;text-align:left;vertical-align:top;font-size:11.5px}th{background:#ececec}ol{margin:0;padding-left:18px}li{margin-bottom:2.5px}.h{border:2px solid #111;padding:6px 9px;margin-top:9px}"""


def page():
    ol = lambda xs: "<ol>" + "".join(f"<li>{x}</li>" for x in xs) + "</ol>"
    return f"""<!doctype html><meta charset="utf-8"><title>Collar harness 15A-H1</title><style>{CSS}</style><div class="p" id="p">
<div class="t"><div><h1>Collar cable harness 15A-H1</h1>Battery, solar, sensor and signal wiring between two sealed pods on a livestock collar. Outdoor use.</div>
<div><b>Rev {REV}</b> &nbsp; {DATE} &nbsp; Sheet 1 of 1<br><b>REQUEST FOR QUOTE. NOT RELEASED TO BUILD.</b></div></div>
{drawing()}
<div class="g"><div><h2>Parts for one harness</h2>{table(("Ref", "Qty", "Part", "Accepted equal"), PARTS)}</div>
<div><h2>Notes</h2>{ol(NOTES)}<div class="h"><h2>HOLDS: we must clear these before you build</h2>{ol(HOLDS)}</div></div>
<div><h2>Test every harness</h2>{table(("From", "To", "Note"), TESTS)}
<p style="margin:6px 0 0">Every other pair of pins must be open. Read a connection through TH1 as open. P1-3 and P1-7 must also be open to each other.</p><h2>Please quote</h2>{ol(ASKS)}</div></div></div>"""


def main():
    check()
    head, rows = wire_list()
    with (HERE / "wire-list.csv").open("w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([head, *([str(c).replace("−", "-") for c in row] for row in rows)])
    with tempfile.TemporaryDirectory() as d:
        src = Path(d, "sheet.html")
        src.write_text(page())
        pdf = HERE / "harness-sheet.pdf"
        subprocess.run(["chromium", "--headless", "--disable-gpu", f"--user-data-dir={d}/profile", "--no-pdf-header-footer", f"--print-to-pdf={pdf}", src.as_uri()],
                       check=True, capture_output=True)
        subprocess.run(["pdftoppm", "-r", "130", "-png", "-singlefile", pdf, HERE / "harness-sheet"], check=True)
    print("nets match WIRING.csv and the carrier")


if __name__ == "__main__":
    main()
