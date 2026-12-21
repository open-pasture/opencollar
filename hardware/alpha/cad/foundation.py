"""Dimensions in mm. Origin at centre of exterior floor, +Z outward."""

import manifold3d as m, numpy as np, trimesh as tm
from itertools import product
from pathlib import Path

M = m.Manifold
L, W, H = 156, 92, 33
T = 4
lid = list(product((-65, 65), (-31, 31)))
mount = list(product((-20, 20), (-32, 32)))
# section stations: z, perimeter inset, corner radius
styles = {
    "Pebble": [
        (0, 6, 17),
        (1, 3.5, 18),
        (3, 1.6, 19),
        (6, 0.5, 20),
        (10, 0, 20),
        (23, 0, 20),
        (29, 0.5, 20),
    ],
    "Keel": [(0, 6, 9), (8, 0, 12), (14, 0, 12), (25, 1, 12), (29, 1, 12)],
    "Arc": [(0, 3, 24), (3, 1, 26), (6, 0, 29), (12, 0, 29), (21, 1, 28), (29, 1, 27)],
}


def box(x, y, z, l, w, h):
    return M.cube((l, w, h)).translate((x - l / 2, y - w / 2, z))


def pin(x, y, z, d, h):
    return M.cylinder(h, d / 2, quality=48).translate((x, y, z))


def rr(l, w, r, z, h):
    return (
        m.CrossSection.square((l - 2 * r, w - 2 * r), True)
        .offset(r, quality=96)
        .extrude(h)
        .translate((0, 0, z))
    )


def loft(rows):
    rings = []
    for z, i, r in rows:
        rings.append(
            np.array(
                [
                    (
                        np.cos(t) * r + sx * (L / 2 - i - r),
                        np.sin(t) * r + sy * (W / 2 - i - r),
                        z,
                    )
                    for j, (sx, sy) in enumerate([(1, 1), (-1, 1), (-1, -1), (1, -1)])
                    for t in np.linspace(j * np.pi / 2, (j + 1) * np.pi / 2, 25)
                ]
            )
        )
    return M.batch_boolean(
        [M.hull_points(np.vstack(pair)) for pair in zip(rings, rings[1:])], m.OpType.Add
    )


def shells(style):
    rows = styles[style]
    _, i, r = rows[-1]
    base = loft(rows) - rr(143, 79, 21, 3, 28)

    # outside perimeter cord, concentric with seam
    def track(d):
        return rr(L - 2 * (i + d), W - 2 * (i + d), r - d, 27.5, 2)

    groove = track(1.3) - track(4.2)
    cap = loft(
        [
            rows[-1],
            (30, i, r),
            (31, i + 0.3, r - 0.3),
            (32, i + 1, r - 1),
            (33, i + 3, r - 3),
        ]
    )
    for x, y in lid:
        base += pin(x, y, 2.9, 11, 26.1)
        base -= pin(x, y, 23, 4, 7)
        cap = cap - pin(x, y, 28, 3.4, 6) - pin(x, y, 31, 6.6, 3)
    base -= groove
    # integrated external plinth, blind bores opening inward
    base += rr(58, 78, 9, -8, 8.5)
    plate = rr(58, 78, 9, -13 - T, 5)
    for x, y in mount:
        base -= pin(x, y, -9, 4, 7)
        plate = plate - pin(x, y, -14 - T, 3.4, 7) - pin(x, y, -14 - T, 6.6, 3)
    solar = cap - box(0, 0, 31.8, 116, 69, 3) - box(-41, -4, 28, 9, 16, 6)
    return dict(base=base, solar=solar, blank=cap, plate=plate)


def mesh(s):
    a = s.to_mesh()
    return tm.Trimesh(a.vert_properties[:, :3], a.tri_verts)


import math

ROOT = Path(__file__).resolve().parent


def stl(name):
    a = tm.load(ROOT / "inputs" / name)
    return M(m.Mesh(a.vertices.astype("f"), a.faces.astype("uint32")))


base, cap = stl("base.stl"), stl("cap.stl")
plain = shells("Pebble")["blank"]
pv = box(0, 0, 32.2, 113.5, 66.5, 3.1)
drivers = sum([pin(x, y, 31, 6, 70) for x, y in lid], M())


def tr(o, x, z, a):
    return o.rotate((0, a, 0)).translate((x, 0, z))


X, Z = 76, 29
ang = 59


def P(a):
    return tr(a, X, Z, ang)


patch = P(box(0, 0, -3.5, 35, 35, 7))
pocket = P(box(0, 0, -4.2, 36.4, 36.4, 8.4))


def ball(x, y, z, r):
    return M.sphere(r, quality=48).translate((x, y, z))


def hull(objs):
    return M.batch_hull(objs)


def slab(z, h):
    return box(0, 0, z, 300, 160, h)


def bulge(end, y, z, r):
    return hull([ball(x, j, z, r) for x in (68, end - r) for j in (-y + r, y - r)])


def path(d):
    a = rr(155, 91, 20, 0, 1).slice(0.5)
    b = rr(30, 52, 12, 0, 1).translate((end - 15, 0, 0)).slice(0.5)
    return (a + b).hull().offset(-d, quality=96)


def extr(s, z, h):
    return s.extrude(h).translate((0, 0, z))


def shifted(a, d):
    return a.translate(
        (-math.cos(math.radians(ang)) * d, 0, math.sin(math.radians(ang)) * d)
    )


def designF(length):
    global end
    end = length
    # extend only the end, keep original base internal supports.
    land = extr(path(0), 26.8, 2.2) ^ box(96, 0, 25, 58, 92, 6)
    nose = hull([land, bulge(end, 47 / 2, 15, 10), bulge(end - 6, 21, 9, 7)])
    cavity = rr(143, 79, 21, 3, 28)
    orig = loft(styles["Pebble"])
    # round the extension continuously into original side walls, preserve foot
    newend = hull(
        [
            rr(30, 52, 12, 16, 13).translate((end - 15, 0, 0)),
            rr(27, 49, 12, 9, 1).translate((end - 15, 0, 0)),
            rr(24, 46, 12, 5, 1).translate((end - 16, 0, 0)),
            rr(18, 40, 9, 2, 1).translate((end - 17, 0, 0)),
            rr(14, 36, 7 - 0.1, 0, 1).translate((end - 19, 0, 0)),
        ]
    )
    extension = (hull([orig, newend]) - orig) ^ box(90, 0, -1, 90, 100, 32)
    body = base + extension
    for x, y in lid:
        body -= pin(x, y, 23, 4, 8)
        body -= pin(x, y, 28.6, 8.6, 0.4) - pin(x, y, 28.5, 5, 0.7)
    # restore old groove, then cut continuous new groove
    old = lambda d: rr(155 - 2 * d, 91 - 2 * d, 20 - d, 27.5, 1.5)
    body += old(1.3) - old(4.2)
    groove = extr(path(1.3) - path(4.2), 27.5, 2)
    body -= groove
    global skinB, skinT
    skinB = body
    body -= hull([pocket, shifted(pocket, 35)])
    # continuous end relief for the coax to the interior from the back of patch
    cable = (pin(56, 12, 24, 4, 4) + P(pin(1, 12, -6, 4, 2.5))).hull()
    body -= cable
    # top tapers to a soft crest, then blends to extended common seam
    lip = hull(
        [
            extr(path(0), 29, 1),
            extr(path(0.5), 30, 1),
            extr(path(2), 31, 1),
            extr(path(3), 32, 0.8),
        ]
    ) ^ box(98, 0, 28, 80, 94, 6)
    crest = hull(
        [P(ball(-16.8, y, k, 5.55)) for y in (-16.8, 16.8) for k in (-2.5, 2.5)]
    )
    dome = hull(
        [
            crest,
            rr(31, 51, 10, 29, 2).translate((end - 16, 0, 0)),
            bulge(end - 0.5, 23, 28, 7),
        ]
    ) ^ slab(29, 40)
    dome = dome - box(0, 0, 31.8, 116, 69, 50)
    for x, y in lid:
        dome -= pin(x, y, 29, 9, 60)
    top = cap + lip + dome
    for x, y in lid:
        top = top - pin(x, y, 28, 3.4, 6) - pin(x, y, 31, 6.6, 45)
    skinT = top
    top -= hull([pocket, pocket.translate((0, 0, -35))])
    top -= pin(-65, -17, 28, 3.4, 6)
    flex = rr(16, 49, 3, 33, 4).translate((-67, 0, 0)) - box(-67, 0, 32, 13, 46, 3.5)
    return body, top, groove, flex, dome


b, t, g, f, d = designF(93)
simple = (t ^ slab(29, 4)) + cap
# Restore the flat panel pocket and leave the ballast face plain.
simple = (simple - box(0, 0, 31.8, 116, 69, 4) - box(-40, 0, 28, 12, 20, 6)) + cap
flat = (t ^ slab(29, 4)) + plain
fill = rr(26, 18, 4, -8, 8.1).translate((0, -34.8, 0)) ^ rr(58, 78, 9, -8, 9)
body = (b - box(0, -35, -16, 26, 18, 8)) + fill
# Closed pilot inside the common floor. Leave closed for all dry fits.
membrane = pin(0, 34.8, 1.8, 5.6, 1.2)
body += membrane
A, B, C = t, simple, flat
# Open frame with base rungs at X +/-33. Two replaceable ties pass beneath the weight.
keeper = rr(110, 50, 4, 3, 16) - box(0, 0, 6.5, 105, 45, 14) - rr(100, 39, 4, 2, 6)
for x in (-33, 33):
    keeper += box(x, 0, 3, 12, 49, 4.5)
    # Recess the band 1.7mm from underside, including the side walls.
    keeper -= box(x, 0, 2, 6, 56, 2.7)
    for sign in (-1, 1):
        keeper -= box(x, sign * 25, 3, 6, 2.6, 17)
        keeper -= box(x, sign * 24, 6.5, 6, 6, 14)
# End wings between the bosses index X & Y. Four capped columns stop at 28.4.
for sx, sy in product((-1, 1), repeat=2):
    keeper += box(58.0 * sx, 21 * sy, 3, 12, 6, 8) - box(0, 0, 6.5, 105, 45, 14)
    keeper += box(62 * sx, 23 * sy, 3, 7, 6, 25.4)
    keeper -= pin(65 * sx, 31 * sy, 2, 12.1, 28)
# Datum tabs to the flat sidewalls. Boss shoulders above constrain rotation.
for sy in (-1, 1):
    for sx in (-1, 1):
        keeper += box(45 * sx, 31.6 * sy, 3, 4, 14.6, 5)
for sx in (-1, 1):
    keeper += box(62.25 * sx, 0, 3, 17.5, 4, 6)


def ballast(n):
    assert n in range(3, 9)
    return box(0, 0, 7.5, 104, 44, n * 1.4)


steel = ballast(8)


# Revision G1. Continuous tie centerlines, 2.2 mm assumed inner radius.
def loop(n, x):
    assert 3 <= n <= 8
    top = 7.5 + 1.4 * n
    h = top - 4.7
    strip = rr(51.6, h + 2.6, 3.5, -2.4, 4.8) - rr(49, h, 2.2, -3.4, 6.8)
    return strip.rotate((90, 0, 90)).translate((x, 0, (top + 4.7) * 0.5)) + box(
        x, 5, top, 8, 9, 6
    )


def bands(n):
    return [loop(n, x) for x in (-33, 33)]


for x in (-33, 33):
    # relieve lower corners of the original rung, leave full bearing flat in the middle
    profile = rr(49, 20, 2.2, -4, 8).rotate((90, 0, 90)).translate((x, 0, 14.7))
    keeper -= box(x, 0, 4.6, 6.4, 54, 3.1) - profile


def _make_A():
    """Station A lid: 59-deg covered GPS, full solar pocket, integrated LTE radome pocket.
    Eliminates the separate LTE cover piece (f) and top lid through-hole; shading not qualified.
    """
    # Start from 03F lid A without the exterior LTE through-hole at (-65, -17)
    s = t + pin(-65, -17, 29.0, 4.4, 3.9)

    # Low-profile blended LTE radome fairing (max z=33.9, 1.4 mm below solar glass z=35.3)
    # Centered at x=-65.2 (right edge -58.0, clearing solar panel pocket at -58.0 and pv at -56.75)
    fairing = M.batch_hull(
        [
            rr(14.4, 48.0, 3.6, 31.2, 0.4).translate((-65.2, 0, 0)),
            rr(12.2, 45.6, 2.8, 33.6, 0.3).translate((-65.2, 0, 0)),
        ]
    )
    # Ensure fairing never touches solar pocket or lid screw counterbores
    fairing -= box(0, 0, 31.7, 116.1, 69.1, 5.2)
    for x, y in lid:
        fairing -= pin(x, y, 28.0, 9.0, 12.0)
    s = s + fairing

    # Underside LTE flex antenna pocket (12.6 x 46.0 x 2.0 mm, strictly inside cavity rr(143,79,21))
    # G2 flat adhesive land at 31 mm. Inspect bridge sag before fit.
    s -= box(-64.5, 0, 28.8, 12.6, 46, 2.2)

    # Molded underside 'A' mark inside cavity (clear of solar feed and gasket)

    # Ensure solar feed slot clears both the cargo feed (-41, -4) and 03F (-40, 0)
    s -= box(-41.0, -4.0, 28.0, 9.5, 15.5, 6.0)

    # Re-ensure crisp lid screw bores
    for x, y in lid:
        s = s - pin(x, y, 28.0, 3.4, 6.0) - pin(x, y, 31.0, 6.6, 45.0)

    return s


def _make_B():
    """Station B lid: flat full-solar lid with lightweighted nose underside & molded 'B' mark."""
    s = simple
    # Ensure solar feed slot clears both the cargo feed (-41, -4) and 03F (-40, 0)
    s -= box(-41.0, -4.0, 28.0, 9.5, 15.5, 6.0)
    # Lightweight underside pocket in the non-GPS nose extension (strictly inboard of gasket roof)
    nose_pock = rr(16.0, 32.0, 6.0, 28.9, 1.9).translate((71.0, 0, 0))
    # Keep gasket roof strictly untouched (offset inward by 5.2 mm from outer path)
    safe_inner = extr(path(5.5), 28.8, 3.0)
    s -= nose_pock ^ safe_inner
    for x, y in lid:
        s = s - pin(x, y, 28.0, 3.4, 6.0) - pin(x, y, 31.0, 6.6, 10.0)
    return s


def _make_clamp():
    """58 mm flat strap clamp plate:
    1. Fills unused negative-side U-notch at y=-34.8 (symmetric clamping, zero unused cutout).
    2. Retains positive-side haptic clearance notch at y=+34.8.
    3. Adds smooth R3.8 radiused strap lead-out transitions on both x=±29 belt exit edges (|y|<=27),
       intended to reduce local bending at 749, 1025, and 1300 mm neck circumferences.
    4. Smooth neck-facing underside (z=-17) with 1.2 mm anti-chafe perimeter chamfer; prints flat with ~0 support.
    """
    # Start from full 58x78x5 rounded plate (z=-17..-12)
    base_pl = rr(58, 78, 9, -17.0, 5.0)

    # Retain ONLY the positive haptic motor clearance notch at y=+34.8 (matching original plate notch)
    pos_notch = box(0, 34.8, -17.5, 25.6, 17.6, 6.0)
    s = base_pl - pos_notch

    # Smooth R3.8 radiused belt exit transitions at x=±29, z=-12 across belt zone (|y|<=27.0)
    # Replaces sharp 90-deg belt exit corners with a curved tangential exit ramp!
    r_tr = 3.8  # drops smoothly from z=-12.0 at |x|=25.2 to z=-15.8 at |x|=29.0 (keeps 1.2 mm blunt edge)
    for sx in (-1, 1):
        # Cylinder centered at (sx*(29 - r_tr), 0, -12 - r_tr), radius r_tr, axis along Y
        cyl = (
            M.cylinder(55.0, r_tr, quality=64)
            .translate((0, 0, -27.5))
            .rotate((90, 0, 0))
            .translate((sx * (29.0 - r_tr), 0, -12.0 - r_tr))
        )
        corner_box = box(
            sx * (29.0 - r_tr / 2.0), 0, -12.0 - r_tr, r_tr + 0.2, 54.0, r_tr + 0.2
        )
        cut_wedge = corner_box - cyl
        s -= cut_wedge

    # Anti-chafe 1.2 mm perimeter chamfer on neck-facing bottom edge (z=-17)
    outer_bot = rr(58.0, 78.0, 9.0, -17.1, 1.3)
    chamf_inner = M.batch_hull(
        [
            rr(55.6, 75.6, 7.8, -17.1, 0.1),
            rr(58.0, 78.0, 9.0, -15.8, 0.1),
        ]
    )
    s -= outer_bot - chamf_inner

    # 4 M3 counterbored screw holes at mount = (±20, ±32)
    for x, y in mount:
        s = s - pin(x, y, -18.0, 3.4, 7.0) - pin(x, y, -18.0, 6.6, 3.0)

    return s


A = _make_A()
B = _make_B()
clamp = _make_clamp()
flexLTE = box(-64.5, 0, 29.65, 12, 45, 1)
C = flat
bond = box(-64.5, 0, 30.65, 12, 45, 0.35)


def rounded(points, r=4):
    p = np.array(points, dtype=float)
    out = [p[0]]
    for a, o, b1 in zip(p, p[1:], p[2:]):
        u = (a - o) / np.linalg.norm(a - o)
        v1 = (b1 - o) / np.linalg.norm(b1 - o)
        theta = np.arccos(np.clip(np.dot(u, v1), -1, 1))
        d = r / np.tan(theta / 2)
        if d < 1e-7:
            continue
        if d > 1e-6 + 0.5 * min(np.linalg.norm(a - o), np.linalg.norm(b1 - o)):
            print("BEND SHORT", o, d)
        center = o + (u + v1) / np.linalg.norm(u + v1) * r / np.sin(theta / 2)
        for frac in np.linspace(0, 1, 10):
            e = o + d * (u * (1 - frac) + v1 * frac) - center
            out.append(center + r * e / np.linalg.norm(e))
    out.append(p[-1])
    return np.array(out)


def tube(p, r):
    s = [M.sphere(r, quality=12).translate(q) for q in p]
    return M.batch_boolean([(a + b1).hull() for a, b1 in zip(s, s[1:])], m.OpType.Add)


paths = {
    "gpswire": [
        (-3, 29, 24),
        (0, 26, 25),
        (0, 9, 26),
        (13, 8, 26),
        (55, 12, 26),
        (65, 12, 26),
        (72.5, 12, 26),
    ],
    "ltewire": [
        (-3, 20, 24),
        (-7, 15, 26),
        (-17, 10, 27.4),
        (-55, 10, 27.4),
        (-65, 2, 27.2),
        (-65, -17, 28.4),
    ],
}
