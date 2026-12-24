"""Write every printed part to ../stl, each on its print face.

    python -B build.py [collar.py]        a collar with geometry of its own writes to its own folder's stl/ instead
"""
import loadout
import pods
import strapkit
from shape import bed, tm

OUT = loadout.STL
PARTS = {**pods.PARTS, **strapkit.PARTS}         # name: (shape, printed per collar, flip onto its print face)
TPU = strapkit.TPU | pods.TPU
RIBS = pods.RIBS                                 # break-out ribs, printed with the part and thrown away
EXTRA = {**{"coupons/" + k: v for k, v in pods.coupons().items()}, **{"tools/" + k: v for k, v in strapkit.TOOLS.items()}}


def printed(name, s):
    return s + RIBS[name] if name in RIBS else s


def grams(name, volume):
    """Solid plastic. An upper estimate: the slicer figures are in ../print/slices.csv."""
    return volume * (strapkit.TPU_G if name in TPU else strapkit.PETG_G)


def export():
    for name, (s, count, flip) in {**PARTS, **EXTRA}.items():
        path = OUT / (name + ".stl")
        path.parent.mkdir(parents=True, exist_ok=True)
        bed(printed(name, s), flip).export(path)
        r = tm.load(path)
        print(f"{name:26s} x{count} {r.extents.round(1)}  {grams(name, r.volume):5.1f} g solid")
        assert r.is_volume and r.body_count == 1 and r.area_faces.min() > 0, name


if __name__ == "__main__":
    if loadout.FILE and not loadout.OWN_SHAPE:
        raise SystemExit(f"{loadout.NAME} prints the platform's parts as they are: nothing to write")
    export()
