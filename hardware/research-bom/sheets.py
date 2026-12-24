"""Draw a parts sheet for each of the five R1 research collars: research-bom.pdf, sheets/*.png and csv/*.csv.

    python -B sheets.py <research-r1 folder> [--keep]     needs pannier15/cad/requirements.txt, vtk, pillow, openpyxl, chromium, pdftoppm

Quantities come from allocation.csv (the owner's approved list) and platform/BOM.csv (the Pannier 15A case).
Prices come from OpenCollar-R1-BOM.xlsx. On-hand counts come from ../INVENTORY.md, copied into HAVE below.
--keep reuses the renders already in images/.
"""
from html import escape
from pathlib import Path
import csv
import math
import subprocess
import sys
import tempfile

import openpyxl

HERE = Path(__file__).resolve().parent
IMG, PNG, CSV = HERE / "images", HERE / "sheets", HERE / "csv"
R1 = Path(next(a for a in sys.argv[1:] if not a.startswith("-"))).resolve()

# id, name, job, what is different, what is still open on this collar only
C = [
    ("R1-01", "Falcon", "Records GPS position once a second and motion 25 times a second. Sends a summary every five minutes.", "The common build.", []),
    ("R1-02", "Wren", "Tests how much battery can be saved: motion wake, fewer GPS fixes, batched uploads and sleep.", "Same parts as Falcon. Only the firmware differs.", []),
    ("R1-03", "Kestrel", "Records motion 50 times a second, in timed bursts matched to video of the cow.", "Same parts as Falcon. Only the firmware differs.", []),
    ("R1-04", "Osprey", "Compares two GPS receivers on the same cow and clock.", "Falcon plus a second GPS receiver, two matching GPS antennas in a wider nose, and a third current monitor.",
     ["Antennas 27 mm apart: bench test before printing", "LTE sticker on the lower wall: not tested", "SMA adapter: no maker's size, 33 mm is kept"]),
    ("R1-05", "Swift", "Tests fence changes with no signal, and logs when a cue would have fired. Cues stay off.", "Falcon plus a buzzer, a vibration motor and its driver. Cue power is unplugged for tracking trials.",
     ["Cue timeout: no circuit. Room for 25 × 35 × 5 mm", "Seven sound holes are drilled by hand, on this collar only"]),
]
SHORT = {
    "Makerdiary nRF9151 Connect Kit": "nRF9151 Connect Kit, LTE and GPS antennas", "Hologram Hyper nano-SIM (4FF)": "Hologram Hyper SIM, nano", "Adafruit 4502 ISM330DHCX": "Motion sensor, Adafruit 4502",
    "Adafruit 4885 SHT40": "Humidity sensor SHT40, Adafruit 4885", "Adafruit 4682 microSD SPI": "microSD board, Adafruit 4682", "SanDisk High Endurance SDSQQNR-032G-GN6IA": "SanDisk High Endurance 32 GB card",
    "Adafruit 5832 INA228": "Current monitor INA228, Adafruit 5832", "Voltaic P124, 6 V ETFE": "Solar panel, Voltaic P124", "Adafruit 353, protected 1S 6600 mAh": "Battery 6600 mAh, Adafruit 353",
    "Adafruit 372, 10 kΩ NTC": "Thermistor 10 k, Adafruit 372", "SparkFun PRT-17259 flexible Qwiic 100 mm": "Qwiic cable 100 mm", "SparkFun GPS-18037 MAX-M10S breakout": "Second GPS receiver, GPS-18037",
    "Compact GNSS antenna and short SMA lead": "GPS antennas and adapter", "GNSS load switch, harness and retention": "GPS power switch and wiring", "SparkFun BOB-24474 Qwiic buzzer": "Buzzer, SparkFun BOB-24474",
    "Adafruit 2305 DRV2605L": "Vibration driver, Adafruit 2305", "Adafruit 1201 vibrating mini motor": "Vibration motor, Adafruit 1201", "Qwiic and motor leads, restraint": "Cue leads and restraint",
    "Independent output timeout and inhibit": "Cue timeout and inhibit", "Independent charge guard and power isolation": "Charge guard", "Module carrier and keyed headers": "Carrier board and headers",
    "Sealed A–B harness and panel leads": "Cable harness and panel leads", "Internal mounts and insulation": "Inside mounts and insulation", "Sealing and panel attachment": "Seals and panel tape",
    "Heritage 48 in blue cow neck strap": "Blue cow neck strap, 48 in", "Release and closure prototype": "Breakaway release", "Weather-resistant identification": "Collar ID label",
    "Adafruit 5580 MAX17048": "Fuel gauge, Adafruit 5580", "Adafruit 4755 BQ24074": "Solar charger, Adafruit 4755", "Pololu 4012 U3V40F5": "5 V supply, Pololu 4012", "Pololu 2830 D24V10F3": "3.3 V supply, Pololu 2830",
    "PETG for Dimple 09D bench housings": "PETG for Dimple 09D", "Adafruit 4255 M3 × 4 brass insert": "M3 brass insert", "M3 × 6 stainless button screw": "M3 × 6 lid screw",
    "M3 × 10 or M3 × 12 stainless button screw": "M3 × 10 or 12 clamp screw", "C cassette inert shims and retention": "Dimple ballast cassette",
}
# Proposed by the platform's CAD, not approved by the owner. From SUBSTITUTED in platform/cad/parts.py, in plain words.
SWAP = {"Adafruit 5580 MAX17048": "battery monitor", "Adafruit 4755 BQ24074": "carrier, same chip", "Pololu 4012 U3V40F5": "not needed", "Pololu 2830 D24V10F3": "the Kit's own 3.3 V",
        "PETG for Dimple 09D bench housings": "15A prints, 203 g", "Adafruit 4255 M3 × 4 brass insert": "28 square nuts", "M3 × 6 stainless button screw": "12 of M3 × 16", "M3 × 10 or M3 × 12 stainless button screw": "8 of M3 × 10",
        "C cassette inert shims and retention": "steel throat bar", "SparkFun PRT-17259 flexible Qwiic 100 mm": "3 of 50 mm"}
NOTE = {"Adafruit 353, protected 1S 6600 mAh": "not approved", "Independent charge guard and power isolation": "no circuit yet", "Release and closure prototype": "no design yet", "Weather-resistant identification": "no design yet",
        "Module carrier and keyed headers": "not ordered", "Sealed A–B harness and panel leads": "not ordered",
        "Compact GNSS antenna and short SMA lead": "now 2 Quectel, about $6 each", "GNSS load switch, harness and retention": "switch is on the carrier", "Independent output timeout and inhibit": "no circuit yet"}
EXTRA = {"SparkFun GPS-18037 MAX-M10S breakout", "Compact GNSS antenna and short SMA lead", "GNSS load switch, harness and retention", "SparkFun BOB-24474 Qwiic buzzer", "Adafruit 2305 DRV2605L",
         "Adafruit 1201 vibrating mini motor", "Qwiic and motor leads, restraint", "Independent output timeout and inhibit"}
HAVE = {"Makerdiary nRF9151 Connect Kit": 1, "Hologram Hyper nano-SIM (4FF)": 1, "Adafruit 4502 ISM330DHCX": 1, "Voltaic P124, 6 V ETFE": 2, "Adafruit 353, protected 1S 6600 mAh": 1, "Adafruit 4755 BQ24074": 1,
        "Adafruit 372, 10 kΩ NTC": 1, "Adafruit 4255 M3 × 4 brass insert": 50, "Heritage 48 in blue cow neck strap": 1, "SparkFun GPS-18037 MAX-M10S breakout": 1, "SparkFun BOB-24474 Qwiic buzzer": 1}
# Case parts that differ on one collar, from osprey/changes.csv, osprey/FIT.md and swift/FIT.md: item start -> (new name, quantity), None removes it
BAR = {"Mild steel throat bar": ("Steel throat bar 2 x 4 3/4 x 1/2 in", 1)}
CHANGE = {"Osprey": {**BAR, "PETG": ("PETG", 206), "TrackerShell": ("TrackerShell, Osprey's own", 1), "U.FL plug to": None}, "Swift": BAR}
ADDED = {"Osprey": [("Quectel YFGA025E3DM GPS antenna", 2, "Tracker nose"), ("SMA plug to U.FL jack adapter", 1, "Tracker"), ("Qwiic cable 100 mm", 1, "Tracker"), ("M3 x 11 male-female standoff", 2, "Carrier"), ("30 AWG wire 15 to 20 mm", 5, "Tracker")]}
# platform/BOM.csv lines that allocation.csv already counts
IN_LIST = ("collar only", "electronics")
ALSO = ("Nylon strap 1 3/4", "Cable harness to WIRING", "OpenCollar carrier board")

CSS = """@page{size:17in 11in;margin:0}*{box-sizing:border-box}body{margin:0;font:14px/1.3 'Liberation Sans',Arial,sans-serif;color:#1b2022;-webkit-print-color-adjust:exact}
.p{width:1632px;height:1055px;padding:28px 36px;overflow:hidden;page-break-after:always;position:relative}h1{font-size:34px;margin:0;line-height:1.1}h2{font-size:15px;margin:0 0 3px}
.s{font-size:18px;color:#3c4549;margin:3px 0 10px}.tag{position:absolute;right:36px;top:30px;font-size:17px;font-weight:700;background:#33393b;color:#fff;padding:6px 13px;border-radius:5px}
img{display:block;border-radius:5px;background:#f4f2ed;object-fit:contain;width:100%}figure{margin:0}figcaption{font-size:13px;color:#4a5458;margin-top:2px}
.top{display:grid;grid-template-columns:300px 1fr 1fr;gap:14px}.cols{display:grid;grid-template-columns:425px 345px 345px 1fr;gap:16px;margin-top:12px}
table{border-collapse:collapse;width:100%}td,th{border-bottom:1px solid #d5d8d2;padding:1.6px 5px;text-align:left;vertical-align:top;font-size:12.4px;line-height:1.24}th{color:#4a5458;font-weight:700}
.n{text-align:right;white-space:nowrap}.x td{background:#fbe9d2}.w{color:#a23b12}.f{position:absolute;left:36px;right:36px;bottom:14px;font-size:12.5px;color:#4a5458}.sum td{font-weight:700;border-top:2px solid #33393b}
.five{display:grid;grid-template-columns:repeat(5,1fr);gap:14px}.five h2{font-size:20px;margin:7px 0 2px}.five .j{min-height:58px}.five .d{min-height:58px}.five p{margin:4px 0;font-size:14.5px}.five img{margin-bottom:5px}ul{margin:0;padding-left:18px}li{margin-bottom:2px}
.two{display:grid;grid-template-columns:1fr 530px;gap:24px}.off td{color:#7b8386}"""


def load():
    alloc = list(csv.DictReader((R1 / "allocation.csv").open()))
    book = openpyxl.load_workbook(R1 / "OpenCollar-R1-BOM.xlsx", data_only=True)
    rows = [r for r in book["Parts"].iter_rows(values_only=True)]
    top = next(i for i, r in enumerate(rows) if r[1] == "Group")
    price = {r[2]: dict(zip(rows[top][1:], r[1:])) for r in rows[top + 1:] if r[2]}
    assert {a["component"] for a in alloc} == set(price), {a["component"] for a in alloc} ^ set(price)
    value = {r[1].split()[-1]: r[2] for r in book["Budget"].iter_rows(values_only=True) if r[1] and str(r[1]).startswith("R1-0")}
    order = next(r[2] for r in book["Budget"].iter_rows(values_only=True) if r[1] == "Fleet order estimate")
    case = [r for r in csv.DictReader((R1 / "platform/BOM.csv").open()) if r["source"] not in IN_LIST and not r["item"].startswith(ALSO)]
    return alloc, price, value, order, case


def buy(p, units):
    """Packs to buy and their cost, with the workbook's own price break."""
    packs = math.ceil(units / p["Units per pack"])
    tier = p["Break at packs"] and packs >= p["Break at packs"]
    return packs, packs * (p["Tier $ / pack"] if tier else p["Base $ / pack"])


WHERE = {"Tracker pod": "Tracker", "Battery pod": "Battery", "Carrier board": "Carrier", "Cable boots and the nose": "Boots, nose", "Nape and pods": "Nape, pods", "Pod floors": "Floors", "Cable boots": "Boots"}


def plain(item):
    """The platform's part name, short enough for the sheet."""
    s = item.replace(".stl", "").replace("tools/", "Tool: ").replace(" x ", " × ").replace("Mild steel", "Steel").replace("Stainless ", "").replace(" low-profile button", " low-profile").replace(" pan-head screw for plastic", " plastic screw")
    s = s.replace("M2 female-female standoff 11 mm with two M2 × 5 screws each", "M2 × 11 standoff and 2 screws").replace("Nylon spacer 5 mm long for M2 and 5 mm round", "Nylon spacer 5 × 5 mm").replace("Nylon-faced closed-cell neoprene 5 mm thick 78 × 64 mm", "Neoprene pad 78 × 64 × 5 mm")
    s = s.replace("U.FL plug to U.FL jack coax 100 mm", "U.FL extension 100 mm").replace("10 k 1% resistor and 100 nF and 10 uF capacitors", "10 k, 100 nF and 10 uF set").replace("Self-fusing rubber mastic tape", "Self-fusing tape")
    return s.split(" with four")[0]


def qty(a, i):
    return int(a[f"{C[i][0]} {C[i][1]}"])


fig = lambda f, cap, h: f'<figure><img src="{(IMG / f).as_uri()}" style="height:{h}px"><figcaption>{cap}</figcaption></figure>'
money = lambda x: f"{x:,.2f}"
FOOT = "Quantities: allocation.csv and platform/BOM.csv in hardware/research-r1. Prices: OpenCollar-R1-BOM.xlsx, before shipping, tax and labour. The R1 platform is still being worked on, so this is a copy from {when}."


def sheet(i, alloc, price, value, case, when):
    cid, name, job, diff, opens = C[i]
    low = name.lower()
    line, total, out, book = [], 0, {"use": "", "extra": "", "lump": "", "swap": ""}, []
    for a in alloc:
        q, k = qty(a, i), a["component"]
        if not q:
            continue
        unit = price[k]["Unit USD"]
        cost, total = q * unit, total + q * unit
        listed = price[k]["Basis"] != "Allowance"
        group = "swap" if k in SWAP else "extra" if k in EXTRA else "use" if listed or k.startswith("Independent charge") else "lump"
        note = f' <span class="w">{NOTE[k]}</span>' if k in NOTE else ""
        if k == "Adafruit 5832 INA228" and q == 3:
            note = ' <span class="w">one more than Falcon</span>'
        if group == "swap":
            out[group] += f'<tr><td>{SHORT[k]}</td><td class="n">{q}{" g" if a["unit"] == "g" else ""}</td><td>{SWAP[k]}</td><td class="n">{money(cost)}</td></tr>'
        else:
            cls = ' class="x"' if group == "extra" or (k == "Adafruit 5832 INA228" and q == 3) else ""
            est = "" if listed else "est. "
            out[group] += f'<tr{cls}><td>{SHORT[k]}{note}</td><td class="n">{q}</td><td class="n">{est}{money(unit)}</td><td class="n">{money(cost)}</td></tr>'
        book.append(["approved list", k, q, a["unit"], money(unit), money(cost), price[k]["Basis"], f"PROPOSED swap: {SWAP[k]}" if k in SWAP else NOTE.get(k, "")])
    assert abs(total - value[name]) < .005, (name, total, value[name])
    rows, last, mine = [], "", []
    for r in case:
        new = next((v for k, v in CHANGE.get(name, {}).items() if r["item"].startswith(k)), r)
        if new:
            mine.append(r if new is r else {**r, "item": new[0], "for_1": str(new[1]), "selection_or_check": f"changed on {name}. See {name.lower()}/ in research-r1", "changed": True})
    at = max(k for k, r in enumerate(mine) if r["source"] == "shelf") + 1
    mine[at:at] = [{"source": "shelf", "item": n, "for_1": str(q), "unit": "pieces", "location": w, "selection_or_check": "only on " + name, "changed": True} for n, q, w in ADDED.get(name, [])]
    for r in mine:
        if r["for_1"] and not r["item"].startswith("tools/"):
            kind = {"print": "Printed", "shelf": "Bought", "cut to size": "Made to order", "made to order": "Made to order"}[r["source"]]
            if kind != last:
                rows.append(f'<tr><th>{kind}</th><th class="n">Qty</th><th>Where</th></tr>')
                last = kind
            unit = {"pieces": "", "g": " g"}.get(r["unit"], " " + r["unit"].split(" of ")[0].rstrip("s"))
            rows.append(f'<tr{" class=x" if "changed" in r else ""}><td>{escape(plain(r["item"]))}</td><td class="n">{r["for_1"]}{unit}</td><td style="white-space:nowrap">{WHERE.get(r["location"], r["location"])}</td></tr>')
        if r["for_1"]:
            book.append(["15A case", r["item"], r["for_1"], r["unit"], "", "", "not priced", r["selection_or_check"]])
    CSV.mkdir(exist_ok=True)
    with (CSV / f"{low}.csv").open("w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([["list", "part", "quantity", "unit", "unit_usd", "line_usd", "price_basis", "note"], *book])
    half = next(k for k, x in enumerate(rows) if "O-ring" in x)
    rows.insert(half, '<tr><th>Bought, continued</th><th class="n">Qty</th><th>Where</th></tr>')
    head = '<tr><th>{}</th><th class="n">Qty</th><th class="n">Each, $</th><th class="n">Line, $</th></tr>'
    extra = head.format(f"Only on {name}") + out["extra"] if out["extra"] else ""
    todo = "".join(f"<li>{o}</li>" for o in [*opens, "Battery: 6600 mAh pack is not approved", "Charge guard: no circuit exists", "Breakaway release: no design yet"])
    batt = "Battery pod, lid off" + (". The charge guard is left out here because it hides the cue parts" if name == "Swift" else "")
    return f"""<div class="p"><div class="tag">{cid}</div><h1>{name}</h1><div class="s">{job} <b>{diff}</b></div>
<div class="top">{fig(low + "-collar.jpg", "Outside. The wider nose holds two antennas" if name == "Osprey" else "Outside. Same case on all but Osprey", 350)}{fig(low + "-tracker.jpg", "Tracker pod, lid off", 350)}{fig(low + "-battery.jpg", batt, 350)}</div>
<div class="cols"><div><table>{head.format("Electronics")}{out["use"]}{extra}{head.format("Lump sums")}{out["lump"]}</table></div>
<div><table>{"".join(rows[:half])}</table></div><div><table>{"".join(rows[half:])}</table></div>
<div><h2>On the approved list, but the 15A case replaces it</h2><table><tr><th>Part</th><th class="n">Qty</th><th>Proposed instead</th><th class="n">Line, $</th></tr>{out["swap"]}</table>
<p style="margin:3px 0 9px">These swaps are proposed. You have not approved them.</p>
<table><tr class="sum"><td>Cost of the whole approved list, one {name}</td><td class="n">${money(total)}</td></tr></table>
<p style="margin:3px 0 9px">"est." is a guess, not a quote. The case parts in the middle have no prices yet and are not in this cost.</p>
<h2>Fit on the drawing: everything</h2><p style="margin:0 0 7px">Not measured. The {"" if name == "Osprey" else "GPS patch, "}charge guard and cable are guesses.</p>
<h2>Still open on {name}</h2><ul class="w">{todo}</ul></div></div><div class="f">{FOOT.format(when=when)}</div></div>"""


def overview(value, when):
    cells = ""
    for cid, name, job, diff, opens in C:
        low = name.lower()
        cells += f"""<div><img src="{(IMG / (low + "-collar.jpg")).as_uri()}" style="height:345px"><h2>{cid} {name}</h2><p class="j">{job}</p>
<img src="{(IMG / (low + "-tracker-bare.jpg")).as_uri()}" style="height:180px"><img src="{(IMG / (low + "-battery-bare.jpg")).as_uri()}" style="height:180px"><p class="d"><b>{diff}</b></p><p>Approved list: <b>${money(value[name])}</b></p></div>"""
    return f"""<div class="p"><h1>The five research collars</h1><div class="s">One case for all five. Only Osprey looks different outside: its nose is wider, for two GPS antennas. Tracker pod above, battery pod below.</div><div class="five">{cells}</div>
<div class="f">Swift's battery pod is drawn without the charge guard, which hides the cue parts. None of these has been built or printed. {FOOT.format(when=when)}</div></div>"""


def fleet(alloc, price, order, case, when):
    rows, full, less = "", 0, 0
    lines = [["part", *(c[1] for c in C), "farm_kit", "workshop", "total", "on_hand", "still_to_buy_units", "order_usd_after_on_hand", "note"]]
    for a in alloc:
        k, p = a["component"], price[a["component"]]
        need, have = int(a["total_units"]), HAVE.get(a["component"], 0)
        each = [qty(a, i) for i in range(5)]
        farm, shop = int(a["farm_kit"]), int(a["workshop"])
        assert sum(each) + farm + shop == need, k
        full += buy(p, need)[1]
        left = max(0, need - have)
        cost = buy(p, left)[1]
        less += cost
        show = [str(n) if n else "" for n in (*each, farm, shop)]
        rows += f'<tr{" class=off" if k in SWAP else " class=x" if k in EXTRA else ""}><td>{SHORT.get(k, k)}{" *" if k in SWAP else ""}</td>' + "".join(f'<td class="n">{s}</td>' for s in show) + \
                f'<td class="n"><b>{need}</b></td><td class="n">{have or ""}</td><td class="n"><b>{left}</b></td><td class="n">{"est. " if p["Basis"] == "Allowance" else ""}{money(cost)}</td></tr>'
        lines.append([k, *each, farm, shop, need, have, left, money(cost), f"PROPOSED swap: {SWAP[k]}" if k in SWAP else NOTE.get(k, "")])
    assert abs(full - order) < .005, (full, order)
    with (CSV / "fleet.csv").open("w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(lines)
    body = "".join(f'<tr><td>{escape(plain(r["item"]))}</td><td class="n">{r["for_1"]}</td><td class="n">{r["for_5_with_spares"]}</td></tr>' for r in case)
    print(f"order with nothing on hand {full:.2f}, after what is on hand {less:.2f}")
    return f"""<div class="p"><h1>Parts for all five research collars</h1><div class="s">Approved list, less what INVENTORY.md says we have. <b>${money(full)}</b> with nothing on hand, <b>${money(less)}</b> after it.</div>
<div class="two"><div><table class="t"><tr><th>Part</th>{"".join(f'<th class="n">{c[1]}</th>' for c in C)}<th class="n">Farm kit</th><th class="n">Workshop</th><th class="n">Total</th><th class="n">Have</th><th class="n">Buy</th><th class="n">Order, $</th></tr>{rows}</table></div>
<div><table class="t"><tr><th>Case parts, Pannier 15A. No prices yet</th><th class="n">One</th><th class="n">Five, with spares</th></tr>{body}</table>
<p style="margin:8px 0 0">Grey with * is on the approved list, but the 15A case proposes to replace it. Orange is only on Osprey or Swift. "est." is a guess, not a quote. Order cost is for full packs. On-hand parts are from photos and slips, and nobody has counted them. The strap, cable harness and carrier board are in the left table. The right table is the common case. Osprey needs its own tracker lid, no U.FL extension, two Quectel YFGA025E3DM antennas, an SMA adapter and two 11 mm standoffs. Osprey and Swift need a 4 3/4 in throat bar.</p></div></div>
<div class="f">{FOOT.format(when=when)}</div></div>"""


def main():
    if "--keep" not in sys.argv:
        with tempfile.TemporaryDirectory() as d:
            for _, name, *_ in C:
                f = R1 / "osprey/collar.py" if name == "Osprey" else Path(d, name.lower(), "collar.py")
                if name != "Osprey":
                    f.parent.mkdir()
                    f.write_text(f'NAME = "{name}"\n')
                subprocess.run([sys.executable, "-B", HERE / "shots.py", *([] if name == "Falcon" else [f]), R1, name.lower()], check=True)
    alloc, price, value, order, case = load()
    when = next((a.split("=")[1] for a in sys.argv if a.startswith("--when=")), "an unknown time")
    html = overview(value, when) + "".join(sheet(i, alloc, price, value, case, when) for i in range(5)) + fleet(alloc, price, order, case, when)
    PNG.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as d:
        src, pdf = Path(d, "s.html"), HERE / "research-bom.pdf"
        src.write_text(f'<!doctype html><meta charset="utf-8"><title>R1 research collars</title><style>{CSS}</style>{html}')
        subprocess.run(["chromium", "--headless", "--disable-gpu", "--allow-file-access-from-files", f"--user-data-dir={d}/p", "--no-pdf-header-footer", f"--print-to-pdf={pdf}", src.as_uri()], check=True, capture_output=True)
        subprocess.run(["pdftoppm", "-r", "130", "-png", pdf, f"{d}/x"], check=True)
        got = sorted(Path(d).glob("x-*.png"))
        assert len(got) == 7, len(got)
        for p, name in zip(got, ["five", *(c[1].lower() for c in C), "fleet"]):
            (PNG / f"{name}.png").write_bytes(p.read_bytes())


if __name__ == "__main__":
    main()
