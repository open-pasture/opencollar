"""Write every printed part of Pannier 14A to ../stl, each on its print face.

    python -B build.py
"""
from pathlib import Path

import pods
import strapkit
from shape import bed, tm

OUT = Path(__file__).resolve().parent.parent / "stl"
PARTS = {**pods.PARTS, **strapkit.PARTS}         # name: (shape, printed per collar, flip onto its print face)
TPU = strapkit.TPU | pods.TPU
EXTRA = {**{"coupons/" + k: v for k, v in pods.coupons().items()}, **{"tools/" + k: v for k, v in strapkit.TOOLS.items()}}


def grams(name, volume):
    """Solid plastic. An upper estimate: the slicer figures are in ../print/slices.csv."""
    return volume * (strapkit.TPU_G if name in TPU else strapkit.PETG_G)


def export():
    for name, (s, count, flip) in {**PARTS, **EXTRA}.items():
        path = OUT / (name + ".stl")
        path.parent.mkdir(parents=True, exist_ok=True)
        bed(s, flip).export(path)
        r = tm.load(path)
        print(f"{name:26s} x{count} {r.extents.round(1)}  {grams(name, r.volume):5.1f} g solid")
        assert r.is_volume and r.body_count == 1 and r.area_faces.min() > 0, name


if __name__ == "__main__":
    export()
