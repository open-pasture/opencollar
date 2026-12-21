"""Nominal geometry checks for Dimple 09D. No machine I/O."""

from itertools import combinations, product
from foundation import (
    g,
    pocket,
    shifted,
    pv,
    patch,
    flexLTE,
    bond,
    steel,
    bands,
    drivers,
    path,
    lid,
    mount,
    paths,
    tube,
    rounded,
    ballast,
)
from dimple import (
    A,
    B,
    C,
    ROOT,
    body,
    box,
    clamp,
    extr,
    keeper,
    np,
    parts,
    pin,
    posts,
    sockets,
    tm,
)


def clear(x, y, limit=1e-5):
    v = (x ^ y).volume()
    assert v <= limit, v


def check():
    for k, s in parts.items():
        f = tm.load(ROOT.parent / "stl" / (k + ".stl"))
        assert (
            f.is_volume
            and f.body_count == 1
            and f.area_faces.min() > 0
            and abs(f.bounds[0, 2]) < 1e-4
        )
        assert abs(f.volume - s.volume()) / s.volume() < 1e-5
        print(
            k,
            "STL volume",
            round(f.volume, 3),
            "minimum triangle area",
            f.area_faces.min(),
        )
    clear(body, g)
    for sy in (-1, 1):
        zone = box(74, 24 * sy, 28, 12, 12, 12)
        s = zone ^ sockets
        print(
            "socket y",
            24 * sy,
            "groove",
            s.min_gap(g, 7),
            "lid pocket",
            s.min_gap((pocket + pocket.translate((0, 0, -35))).hull(), 8),
            "post to track",
            (posts ^ zone).min_gap((pocket + shifted(pocket, 35)).hull(), 10),
        )
        for cap in (A, B, C):
            assert (s.translate((0, 0, 1.9)) - cap - s).volume() < 1e-6
    for k, cap, extras in [
        ("A", A, [pv, patch, flexLTE, bond]),
        ("B", B, [pv]),
        ("C", C, [keeper, steel] + bands(8)),
    ]:
        for x, y in combinations([body, cap, clamp, drivers] + extras, 2):
            clear(x, y)
        assert (extr(path(1.4) - path(4.1), 29.01, 0.19) - cap).volume() < 1e-5
        rev = (posts ^ cap.rotate((0, 0, 180))).volume()
        print(k, "reverse overlap", rev, "post gap", posts.min_gap(cap, 2))
        assert rev > 19 and posts.min_gap(cap, 2) > 0.44
        for x, y in lid:
            clear(pin(x, y, 23.1, 3, 11), body + cap)
        for dz in np.arange(0, 2.01, 0.1):
            clear(cap.translate((0, 0, float(dz))), body)
    for x, y in mount:
        clear(pin(x, y, -18, 3, 15), body + clamp)
    for w, t0 in product((44.45, 50.8), (3, 4)):
        p = clamp.translate((0, 0, 4 - t0))
        clear(box(0, 0, -8 - t0, 210, w, t0), body + p)
        for d in np.arange(0, 15, 0.5):
            clear(p.translate((0, 0, -d)), body)
    print("screws, strap, lid and plate approaches clear", flush=True)
    obs = [body, A, flexLTE, bond, patch]
    for k, p in paths.items():
        wire = tube(rounded(p), 0.6)
        for o in obs:
            clear(wire, o, 0.001)
        obs.append(wire)
        print(k, "clear")
    for d in np.arange(0, 35.1, 0.5):
        for test in [shifted(patch, d), shifted(patch, 35).translate((0, 0, d))]:
            clear(test, body)
        clear(patch, A.translate((0, 0, d)))
    print(
        "patch gap body/lid",
        patch.min_gap(body, 2),
        patch.min_gap(A, 2),
        "vertical +1.5 collision mm3",
        (patch.translate((0, 0, 1.5)) ^ body).volume(),
        flush=True,
    )
    for n in range(3, 9):
        group = [keeper, ballast(n)] + bands(n)
        for x, y in combinations([body, C] + group, 2):
            clear(x, y)
        for d in np.arange(0, 30.1, 0.5):
            for s in group:
                clear(body, s.translate((0, 0, d)))
        print("ballast layers", n, "clear")
    print("PASS nominal geometry")


if __name__ == "__main__":
    check()
