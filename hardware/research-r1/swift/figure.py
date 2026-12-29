"""Two extra pictures into images/: the cue end with the battery pod's lid off, and the timeout circuit. Needs vtk and pillow.

    cd ../platform && ~/pannier-venv/bin/python -B ../swift/figure.py
"""
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
os.environ["R1_COLLAR"] = str(HERE / "collar.py")
sys.path[:0] = [str(HERE.parent / "platform" / "cad"), str(HERE)]
from PIL import Image, ImageDraw, ImageFont                       # noqa: E402
import collar                                                     # noqa: E402
import pods                                                       # noqa: E402
import render                                                     # noqa: E402
from shape import box                                             # noqa: E402

OUT = HERE / "images"
cut = box(0, -39, -1, 80, 46, 60)
render.COLOR.update({"harness cue plug, in LIVE": "#d9822b", "sockets": "#e8e2cf", "chips": "#22292c"})
row = {r.name: r for r in pods.table("battery")}
show = [(k, s ^ cut) for k, s in render.inside("battery") if k not in ("oring", "fuse and harness plugs", "cue timeout board")]
board = row["cue timeout board"].solid()
pcb = collar.pcb()
sockets = render.pods.add([box(x, collar.FACE - 1.475, collar.LOW - 4.25, *collar.SH) for x in collar.SOCKETS.values()]) - pcb
show += [("cue timeout board", pcb), ("sockets", sockets), ("chips", board - pcb - sockets)]
y, z = collar.FACE - 1.5, collar.LOW + 5.3
labels = [("harness cue plug, in LIVE", 21.5, y, z), ("red blank plug, in PARK", 13.5, y, z), ("lead to the cue parts", 5.5, y, z),
          ("re-arm button", -2.4, y, collar.LOW + .5), ("timeout board", -12, y, 20), ("charge guard, over the cue parts", -8, -43, 21.6)]
render.shot("cue-end.jpg", show, (.12, -.55, 1), size=(1500, 950), zoom=1.45, labels=labels, out=OUT)

img = Image.new("RGB", (1600, 860), "#f4f2ed")
d, big, small = ImageDraw.Draw(img), ImageFont.load_default(26), ImageFont.load_default(20)
INK = "#1b1f20"


def block(x, y, w, h, title, lines, fill="#ffffff"):
    d.rounded_rectangle([x, y, x + w, y + h], 10, fill=fill, outline=INK, width=2)
    d.text((x + 14, y + 10), title, fill=INK, font=big)
    for k, t in enumerate(lines):
        d.text((x + 14, y + 48 + 27 * k), t, fill="#3c4447", font=small)


def wire(points, colour=INK, text="", at=None):
    d.line(points, fill=colour, width=4, joint="curve")
    (x0, y0), (x1, y1) = points[-2:]
    a, b = (x1 > x0) - (x1 < x0), (y1 > y0) - (y1 < y0)
    d.polygon([(x1, y1), (x1 - 14 * a - 8 * b, y1 - 14 * b - 8 * a), (x1 - 14 * a + 8 * b, y1 - 14 * b + 8 * a)], fill=colour)
    if text:
        d.text(at, text, fill=colour, font=small)


PINK, RED = "#b8447a", "#b03030"
block(40, 70, 290, 190, "LIVE socket", ["ground, pink, white, yellow", "from the tracker pod.", "Pink is on only while the", "Kit asks for a cue."])
block(620, 70, 330, 150, "U4 load switch", ["Passes pink to the cue parts", "only while the latch says", "armed. Empties them when off."], "#efe4f3")
block(1240, 70, 320, 150, "Cue parts", ["Buzzer 0x34", "Vibration driver 0x5A", "and its motor"])
block(620, 260, 330, 120, "Q2, Q3 bus transistors", ["Cut white and yellow whenever", "the cue parts have no power."])
block(40, 470, 330, 150, "U1 timer, 9.3 s", ["Starts when pink comes on.", "Cleared when pink goes off."], "#efe4f3")
block(620, 470, 330, 150, "U2 latch", ["Armed or locked.", "Lock always wins."], "#efe4f3")
block(1240, 470, 320, 150, "Re-arm button", ["One pulse per press.", "Under the lid only."])
block(620, 690, 330, 130, "U3 supervisor", ["Locks at power-up and", "below 2.93 V."], "#efe4f3")
block(40, 690, 330, 130, "Battery, through 1 k", ["Feeds U1, U2 and U3 only.", "4.2 mA at most."])
wire([(330, 120), (620, 120)], PINK, "pink 3.3 V", (400, 90))
wire([(950, 120), (1240, 120)], PINK, "cue 3.3 V", (1030, 90))
wire([(330, 230), (480, 230), (480, 320), (620, 320)], "#7a7a30", "white, yellow", (350, 200))
wire([(950, 320), (1400, 320), (1400, 220)], "#7a7a30")
wire([(180, 260), (180, 470)], PINK, "Q1 senses pink", (195, 350))
wire([(370, 545), (620, 545)], INK, "9.3 s: lock", (430, 515))
wire([(1240, 545), (950, 545)], INK, "arm", (1080, 515))
wire([(785, 690), (785, 620)], INK, "lock", (800, 645))
wire([(700, 470), (700, 430), (560, 430), (560, 190), (620, 190)], INK, "armed", (575, 400))
wire([(370, 755), (620, 755)], RED, "3.0 to 4.2 V", (430, 725))
d.text((40, 20), "Proposed timeout and lockout. Not laid out, built or tested.", fill=INK, font=big)
OUT.mkdir(exist_ok=True)
img.save(OUT / "timeout-circuit.png")
