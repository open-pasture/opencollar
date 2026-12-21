"""Dimple 09D assembly study. All coordinates in millimetres, same frame as 03G G3."""

from foundation import (
    A,
    B,
    C,
    M,
    ROOT,
    body,
    box,
    clamp,
    extr,
    keeper,
    m,
    mesh,
    np,
    pin,
    tm,
)
import json

CS = m.CrossSection
# Original DM Sans contour snapshot preserves 09 without a runtime font.
word = CS([np.array(p) for p in json.loads((ROOT / "inputs/word.json").read_text())])


def logo(size):
    return CS.batch_boolean(
        [
            CS.square((size * 0.171, size * 0.171), True).translate(
                ((j - 2) * size / 5, (2 - i) * size / 5)
            )
            for i, row in enumerate(["11100", "10100", "11100", "00011", "00011"])
            for j, vv in enumerate(row)
            if vv == "1"
        ],
        m.OpType.Add,
    )


def typ(w):
    return word.scale((w, w))


def pill(w, h, r=None):
    if r is None:
        r = h / 2 - 0.01
    return CS.square((w - 2 * r, h - 2 * r), True).offset(r, quality=64)


def put(cs, x=0, y=0):
    return cs.translate((x, y))


def stamp(cs, z=32.4, top=35):
    return cs.extrude(top - z).translate((0, 0, z))


def dish(cs, d=0.8, slope=1.6, z=33):
    return M.batch_hull(
        [
            stamp(cs.offset(-slope, quality=48), z - d, z - d + 0.03),
            stamp(cs, z, z + 0.04),
        ]
    ) + stamp(cs, z + 0.02, z + 3)


web = box(77.5, 0, 29, 13, 40, 4)
B += web
C += web
C -= dish(put(pill(46, 46, 22.9), -33), 1, 4)
C += stamp(put(logo(24), -33), 31.95, 33)
C -= stamp(put(typ(60), 26))
face = put(logo(11), -36) + put(pill(64, 2), 7)
rail = put(pill(5, 4), -36)
for rot in (0, 180):
    body -= (
        face.extrude(2)
        .rotate((90, 0, 0))
        .translate((0, -45.2, 16.5))
        .rotate((0, 0, rot))
    )
edge = stamp(put(rail, 0, -38.5) + put(rail, 0, 38.5), 34.6, 36)
A -= edge
B -= edge


# Short lead-ins on the inner nose land. One round receiver and one longitudinally
# relieved receiver (long axis parallel to Y) avoid locking in the pin spacing.
def pilot(x, y):
    return pin(x, y, 28.8, 3.4, 0.8) + M.cylinder(0.8, 1.7, 0.9, quality=48).translate(
        (x, y, 29.6)
    )


def socket(x, y):
    return pin(x, y, 28.8, 4.3, 2.1)


posts = pilot(74, -24) + pilot(74, 24)
sockets = socket(74, -24) + M.batch_hull([socket(74, 23.35), socket(74, 24.65)])
# Match the short arrow on the cap interior, plinth, plate belt seat and floor.
arrow = CS(
    [
        np.array(
            [[-6, -0.8], [1, -0.8], [1, -3.4], [6, 0], [1, 3.4], [1, 0.8], [-6, 0.8]]
        )
    ]
)
glyphs = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01111", "10000", "10000", "10000", "10000", "10000", "01111"],
}


def letter(k):
    return CS.batch_boolean(
        [
            put(CS.square((1.12, 1.12), True), c - 2, 3 - r)
            for r, row in enumerate(glyphs[k])
            for c, v in enumerate(row)
            if v == "1"
        ],
        m.OpType.Add,
    )


def label(cap, k):
    # Invert Y for reading after rolling the cap about the strap axis.
    mark = put(letter(k).mirror((0, 1)), -6, -29) + put(arrow, 5, -29)
    return cap - sockets - extr(mark, 28.9, 0.7)


A, B, C = [label(s, k) for s, k in zip((A, B, C), "ABC")]
body += posts
body -= extr(put(arrow, 5, -29), 2.4, 0.7)
body -= extr(put(arrow, 0, -32), -8.1, 0.7)
clamp -= extr(put(arrow, 0, -32), -12.6, 0.7)
# Mark the head end of each tie channel on the adjacent wall top.
for x in (-33, 33):
    for side in (-1, 1):
        keeper -= box(x + side * 5.0, 23.7, 18.4, 1.6, 3.0, 0.8)
parts = dict(Body=body, A=A, B=B, C=C, Plate=clamp, Cassette=keeper)


def export():
    out = ROOT.parent / "stl"
    out.mkdir(exist_ok=True)
    for k, s in parts.items():
        a = mesh(s)
        if k == "Plate":
            a.apply_transform(tm.transformations.rotation_matrix(np.pi, [1, 0, 0]))
        a.apply_translation([126 - a.centroid[0], 126 - a.centroid[1], -a.bounds[0, 2]])
        file = out / (k + ".stl")
        a.export(file)
        r = tm.load(file)
        print(
            k,
            r.is_volume,
            r.body_count,
            r.area_faces.min(),
            r.bounds[0, 2],
            r.extents,
            round(s.volume() * 0.00127, 3),
            flush=True,
        )
        assert (
            r.is_volume
            and r.body_count == 1
            and r.area_faces.min() > 0
            and abs(r.bounds[0, 2]) < 0.001
        )


if __name__ == "__main__":
    export()
