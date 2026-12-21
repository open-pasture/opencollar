from pathlib import Path
import sys

R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R / "cad"))
from dimple import C, body, clamp
from foundation import box, extr, mesh, np, pin, tm, rr, mount

out = R / "coupons"
out.mkdir(exist_ok=True)


def write(name, s, flip=False):
    a = mesh(s)
    if flip:
        a.apply_transform(tm.transformations.rotation_matrix(np.pi, [1, 0, 0]))
    a.apply_translation([126 - a.centroid[0], 126 - a.centroid[1], -a.bounds[0, 2]])
    p = out / (name + ".stl")
    a.export(p)
    a = tm.load(p)
    print(name, a.is_volume, a.body_count, a.extents, a.area_faces.min())
    assert a.is_volume and a.body_count == 1 and a.area_faces.min() > 0


# Full size initial 3 mm of the C cap, including both locating sockets
write("Warp", C ^ box(0, 0, 29, 250, 140, 3))
# paired 1:1 lid and body nose sections on a sacrificial support block
cut = box(77, 0, 24, 34, 72, 14)
rim = body ^ cut
foot = extr(body.slice(24.05).hull(), 22, 2.1) ^ box(77, 0, 22, 34, 72, 3)
write("Nose", rim + foot)
write("Mate", C ^ cut)
# Replica of plinth backed by a sacrificial 2 mm skin, actual blind pilot bottoms kept
seat = (body ^ box(0, 0, -16, 58, 84, 17)) + box(0, 0, 0.99, 58, 84, 1.01)
write("Web", seat, True)
# Simple open references for envelope measurements only
write(
    "Board",
    rr(67, 31, 3, 0, 3) - box(0, 0, -1, 56.48, 20.92, 5) - box(-32, 0, -1, 9, 12, 6),
)
write("Buckle", rr(68, 50, 5, 0, 3) - rr(58.6, 40.6, 3, -1, 5))
# dummies never carry current
write("Patch", box(0, 0, 0, 35, 35, 7))
write("Panel", rr(113.5, 66.5, 3, 0, 3.1))
# Both coupons in one job. Purchased hardware is unnecessary for this test.
pair = []
for k, x in [("Nose", 104), ("Mate", 148)]:
    a = tm.load(out / (k + ".stl"))
    a.apply_translation([x - a.bounds[:, 0].mean(), 126 - a.bounds[:, 1].mean(), 0])
    pair.append(a)
a = tm.util.concatenate(pair)
assert a.body_count == 2 and a.is_volume
a.export(out / "FirstFit.stl")
for t in [3, 4]:
    good = clamp.translate((0, 0, 4 - t))
    bad = good.rotate((0, 0, 180))
    print("Web interface", t, (seat ^ good).volume(), (seat ^ bad).volume())
    assert (seat ^ good).volume() < 0.001 and (seat ^ bad).volume() > 100
for x, y in mount:
    assert (pin(x, y, -8, 3.99, 5.99) ^ seat).volume() < 0.001
