"""Write every printed part to ../stl, each on its print face.    python -B build.py"""
import here
import nosecap
import pods
import soft
import strapkit
from shape import bed, mesh, tm

OUT = here.OUT / "stl"
TURN = {"SoftBridge": (90, 0, 0), "PodShoe": (90, 0, 0), "ShoePlate": (180, 0, 0)}


def cap():
    """The nose's cap, stood on its tip."""
    x, z = pods.NOSE_AT
    return nosecap.cap().translate((-x, 0, -z)).rotate((0, pods.NOSE_A, 0)).rotate((0, -90, 0))


def parts():
    out = {k: bed(s, flip) for k, (s, _, flip) in pods.PARTS.items()}
    out |= {"coupons/" + k: bed(s, flip) for k, (s, _, flip) in pods.coupons().items()}
    s, _, flip = strapkit.PARTS["ThroatSaddle"]
    out["ThroatSaddle"] = bed(s, flip)
    out["NoseCap"] = bed(cap())
    for k, s in {"SoftBridge": soft.bridge()[0], "PodShoe": soft.shoe()[0], "ShoePlate": soft.plate()}.items():
        a = mesh(s.rotate(TURN[k]).simplify(.008))
        a.merge_vertices()
        a.apply_translation(-a.bounds.mean(axis=0) * [1, 1, 0] - [0, 0, a.bounds[0, 2]])
        out[k] = a
    return out


if __name__ == "__main__":
    for name, a in parts().items():
        path = OUT / (name + ".stl")
        path.parent.mkdir(parents=True, exist_ok=True)
        a.export(path)
        r = tm.load(path)
        r.merge_vertices()
        assert r.is_volume and r.body_count == 1 and r.area_faces.min() > 0, name
        print(f"{name:26s} {r.extents.round(1)} mm  {r.volume / 1000:.1f} cm3")
