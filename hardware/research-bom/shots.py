"""Pictures of one research collar from the R1 platform's own CAD, into images/. sheets.py calls this once per collar.

    python -B shots.py [<collar.py>] <research-r1 folder> <falcon|wren|kestrel|osprey|swift>
"""
from pathlib import Path
import sys

root, name = Path(sys.argv[-2]), sys.argv[-1]
sys.path.insert(0, str(root / "platform/cad"))
import assembly
import render
from PIL import ImageFont

OUT = Path(__file__).resolve().parent / "images"
small = ImageFont.load_default
render.ImageFont.load_default = lambda _=0: small(40)          # the sheet shows these pictures small
TEXT = {"cable A": "cable", "cable B": "cable", "SHT40": "SHT40 (under)", "IMU": "motion sensor", "MAX-M10S": "2nd GPS receiver"}


def shot(file, items, *a, **k):
    render.shot(f"{name}-{file}.jpg", items, *a, out=OUT, **k)


def plan(file, p, drop=(), only=None):
    tags = [(t.split(",")[0], *q) for t, *q in render.tags(p)]
    tags = [(TEXT.get(t, t), *q) for t, *q in tags if t not in drop and t not in ("GNSS lead joint", "microSD card") and (only is None or t in only)]
    items = [i for i in render.inside(p) if i[0] not in drop]
    shot(file, items, (0, 0, 1), up=(-1, 0, 0), size=(1700, 1000), zoom=1.15, labels=tags, flat=True)
    shot(file + "-bare", items, (0, 0, 1), up=(-1, 0, 0), size=(850, 560), zoom=1.6, flat=True)


whole = assembly.collar(1070, bought=False) + [(k, s) for k, s in assembly.collar(1070) if k == "steel"]
shot("collar", whole, (.75, -1, .5), size=(1200, 1400), zoom=1.05)
plan("tracker", "tracker")
if name == "swift":      # the guard's place hides the cue boards
    plan("battery", "battery", drop=("charge guard",))
else:
    plan("battery", "battery")
