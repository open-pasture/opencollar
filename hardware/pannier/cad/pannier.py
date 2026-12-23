"""Pannier 11A. Two equal pods hang either side of the nape. Millimetres.

Pod frame, the same for both pods: -X points up the strap to the ridge of the
neck, +X down to the throat, Y along the spine, +Z away from the neck. Z = 0 is
the pod's outside floor and the strap lies under it from Z = -STRAP_T to 0.
The second pod is the same print turned half a turn, so -X still meets the ridge.

    python -B pannier.py        writes ../stl, each part on its print face
"""
from itertools import product
from pathlib import Path

import manifold3d as m
import numpy as np
import trimesh as tm

M, CS = m.Manifold, m.CrossSection
OUT = Path(__file__).resolve().parent.parent / "stl"

# ------------------------------------------------------------- shared joints
STRAP_W, STRAP_T = 50.8, 4.0      # widest strap; 3 to 4 compressed is checked
INSERT_D, INSERT_L = 4.0, 5.5     # pilot for Adafruit 4255 (M3 x 4, OD 4.2)
CLEAR_D, HEAD_D = 3.4, 6.6        # M3 shank and low-profile button head
MOUNT = list(product((-31, 31), (-32, 32)))   # clamp screws, pods and throat
SEAT = 4.0                        # plastic under a clamp screw head
RIDE = 4.5                        # thinnest part of a saddle, between strap and hide
ARCH_POD, ARCH_THROAT = 260, 90   # wider than any neck there: about 240 and 90

# --------------------------------------------------------------------- pods
RIDGE_GAP = 59.0                  # strap from the ridge to each pod's end
HX, HY, R = 76.0, 45.0, 11.0      # half length, half width, corner radius
POD_AT = RIDGE_GAP + HX           # strap from the ridge to each pod's middle
FLOOR, WALL, RIM, LID = 2.6, 2.6, 26.6, 5.6
DECK = 7.0                        # carrier (left pod) or battery (right pod) sits here
LAND, GROOVE_W, GROOVE_D, INNER = 1.6, 2.9, 1.5, 1.5     # 2 mm cord face seal
LID_EDGE = 1.4                    # chamfer on the lid's top edge
LID_SCREWS = [(sx * 68.6, sy * 37.8) for sx in (-1, 1) for sy in (-1, 1)] + [(0, -39.2), (16, 39.2)]
PANEL = (113.0, 66.0, 3.1)        # Voltaic P124, long side down the strap
PANEL_X, RECESS = 13.2, 3.4

CARRIER = (65.0, 58.5, 1.6)       # hardware/carrier rev A3
CARRIER_X1 = 32.0                 # its Kit edge; the harness and SMA edge faces the ridge


def on_carrier(cx, cy):
    """Carrier board coordinates (layout.py, y down) to pod X, Y."""
    return CARRIER_X1 - cx, cy - CARRIER[1] / 2


CARRIER_HOLES = [on_carrier(*p) for p in ((12.39, 24.5), (12.39, 47.0), (62.06, 5.04), (62.06, 30.44))]
PACK = (69.0, 54.0, 18.0)         # Adafruit 353, 6600 mAh, 155 g (owned)
PATCH = (28.0, 28.0, 8.0)         # 1575R-A: 28 scaled from the parts photo, 8 is a guess
PATCH_TILT = 45.0                 # turns the patch back toward the sky
PATCH_AT = (-57.0, 15.8)          # x, z of the patch centre
LTE = (42.0, 1.0, 11.0)           # flex antenna, scaled from the parts photo
LTE_X = 39.5
MOTOR = (0.0, 0.0)                # 10 x 2.7 coin motor on the floor over the clamp
BUZZER = (50.6, -24.0)            # SparkFun BOB-24474, face down over the floor holes
BUZZER_PORT = (50.6, -26.54)
HAPTIC = (50.5, 1.0)              # DRV2605L board
VENT = (58.0, 29.0)               # M6 x 0.75 ePTFE vent, tap drill 5.2
CABLE = 6.2                       # one 8-core cable crosses the nape
BORE_X, BORE_D = -56.0, 7.2       # 45 degree hole in the floor, y = 0, then silicone
SPARE = (24.0, 40.0, 13.0)        # free space kept in the right pod

# ------------------------------------------------------------------- bridge
SLEEVE_L, SLEEVE_T = 68.0, 1.2    # TPU sleeve over strap and cable, two end to end

# ------------------------------------------------------------------- throat
BAR = (50.8, 101.6, 6.35)         # 2 x 1/4 in mild steel flat bar, 4 in long
BARS = 2                          # verify.py checks what each count does
SHOE_FLOOR = 2.4
STEEL = 7.85e-3


def box(x, y, z, l, w, h):
    return M.cube((l, w, h)).translate((x - l / 2, y - w / 2, z))


def pin(x, y, z, d, h):
    return M.cylinder(h, d / 2, quality=48).translate((x, y, z))


def rr(l, w, r):
    return CS.square((l - 2 * r, w - 2 * r), True).offset(r, quality=64)


def dot(x, y, r):
    return CS.circle(r, 48).translate((x, y))


def add(items):
    items = list(items)
    kind = m.OpType.Add
    return (CS if isinstance(items[0], CS) else M).batch_boolean(items, kind)


def ex(cs, z, h):
    return cs.extrude(h).translate((0, 0, z))


def grow(cs, d):
    return cs.offset(d, quality=48)


def steps(z0, z1, dz=0.4):
    edges = np.linspace(z0, z1, max(1, round((z1 - z0) / dz)) + 1)
    return list(zip(edges, edges[1:]))


def chamfer(cs, z0, z1, c):
    """Extrude cs with a stepped 45 degree chamfer c on the z0 edge."""
    return add([ex(grow(cs, -(z0 + c - a)), a, b - a) for a, b in steps(z0, z0 + c)] + [ex(cs, z0 + c, z1 - z0 - c)])


def logo(size):
    rows = ["11100", "10100", "11100", "00011", "00011"]
    return add(CS.square((size * 0.171,) * 2, True).translate(((j - 2) * size / 5, (2 - i) * size / 5))
               for i, row in enumerate(rows) for j, v in enumerate(row) if v == "1")


# ------------------------------------------------------------- pod geometry
outline = rr(2 * HX, 2 * HY, R)
# The seal runs inside every screw: no fastener passes through the sealed volume.
seal = grow(outline, -LAND) - add(dot(x, y, 3.6) for x, y in LID_SCREWS)
seal = grow(grow(grow(grow(seal, -7), 7), 3), -3)         # round it for the cord
groove = seal - grow(seal, -GROOVE_W)
cord = grow(seal, -GROOVE_W / 2)
opening = grow(seal, -(GROOVE_W + INNER))
inside = grow(outline, -WALL)


def slanted(x, d, z0, z1):
    """45 degree cylinder in the XZ plane through (x, 0, 0), rising toward +X."""
    a, b = z0 * 2 ** 0.5, z1 * 2 ** 0.5
    return M.cylinder(b - a, d / 2, quality=48).translate((0, 0, a)).rotate((0, 45, 0)).translate((x, 0, 0))


def pod_body():
    # Cavity in steps. The rim and the insert columns grow out of the wall at 45
    # degrees, so nothing inside needs support.
    rim0, col0 = RIM - 3.4, RIM - INSERT_L - 1.9
    cols = inside - add(dot(x, y, 4.0) for x, y in LID_SCREWS)
    cavity = []
    for a, b in steps(FLOOR, RIM):
        s = inside ^ grow(opening, max(0, rim0 - a)) ^ grow(cols, max(0, col0 - a))
        s = grow(grow(s, 0.05), -0.05).simplify(0.01)     # leave no crumbs under 0.1 wide
        cavity.append(ex(s, a, b - a + 1e-3))
    s = chamfer(outline, 0, RIM, 3.6) - add(cavity) - ex(groove, RIM - GROOVE_D, 5)
    for x, y in LID_SCREWS:
        s -= pin(x, y, RIM - 6.0, INSERT_D, 9)
    base = FLOOR - 0.5
    posts = [pin(x, y, base, 8.6, DECK - base) for x, y in MOUNT]
    posts += [pin(x, y, base, 8.0, DECK - base) for x, y in CARRIER_HOLES]
    posts += [box(x, 0, base, 2.4, 50, DECK - 0.2 - base) for x in (-14, 10)]        # battery rails
    # Stops outside both the carrier and the battery, so one body takes either.
    posts += [box(x, y, base, 1.6, 6, 18 - base) for x, y in ((-36.0, -2), (-36.0, -24), (35.8, -16), (35.8, 16))]
    posts += [box(x, y, base, 8, 1.6, 18 - base) for x, y in ((-18, -30.9), (24, -30.9), (-26, 30.9), (17, 30.9))]
    posts += [pin(BUZZER[0] + sx * 10.16, BUZZER[1] + sy * 10.16, base, d, h) for sx, sy in product((-1, 1), repeat=2)
              for d, h in ((5.4, 3.6 + 0.5), (2.9, 3.6 + 0.5 + 2.6))]                 # buzzer on pins, glued
    posts += [ex(dot(*BUZZER_PORT, 7.5) - dot(*BUZZER_PORT, 5.2), base, 1.0 + 0.5)]   # seat for membrane and foam ring
    posts += [box(HAPTIC[0] + d, HAPTIC[1], base, 1.6, 17, 3.0 + 0.5) for d in (-10, 10)]
    posts += [pin(x, y, base, 3.8, 3.5) for x, y in SHELF_PINS]
    posts += [pin(*VENT, base, 12, 5.2 - base)]
    posts += [slanted(BORE_X, BORE_D + 4.8, -2, 9) ^ box(BORE_X, 0, base, 60, 40, 9 - base)]
    s += add(posts) ^ ex(grow(outline, -0.8), 0, RIM - 0.5)
    for x, y in MOUNT:
        s -= pin(x, y, -1, INSERT_D, INSERT_L + 1)
    for x, y in CARRIER_HOLES:
        s -= pin(x, y, DECK - 5.2, INSERT_D, 9)
    for k in range(7):                                        # sound leaves under the pod, out of the rain
        a = k * np.pi / 3
        s -= pin(BUZZER_PORT[0] + (k > 0) * 3.6 * np.cos(a), BUZZER_PORT[1] + (k > 0) * 3.6 * np.sin(a), -1, 2.0, 5)
    s -= slanted(BORE_X, BORE_D, -9, 20) ^ box(BORE_X, 0, -9, 80, 40, 18.5)
    return s - pin(*VENT, -1, 5.2, 9)


SHELF_PINS = [(-54.0, -11.0), (-54.0, 11.0), (-47.0, -11.0), (-47.0, 11.0)]


def tilted(solid):
    return solid.rotate((0, -PATCH_TILT, 0)).translate((PATCH_AT[0], 0, PATCH_AT[1]))


def patch_shelf():
    """Left pod only. Bonds to the floor and holds the patch facing the sky."""
    l, w, t = PATCH
    plate = tilted(box(0, 0, -t / 2 - 2.0, l + 1.0, w, 2.0) + box(-l / 2 - 1.1, 0, -t / 2 - 2.0, 1.4, 16, 5.0))
    # Side ribs carry the plate; the cable comes up between them.
    under = tilted(box(0, 0, -t / 2 - 42, l + 1.0, w, 41.0))
    ribs = add(box(-57, sy * 11.0, FLOOR, 25.4, 5.6, 40) for sy in (-1, 1)) ^ under
    foot = add(box(-57, sy * 11.0, FLOOR, 25.0, 5.6, 1.6) for sy in (-1, 1))
    s = (plate + ribs + foot) ^ box(-57.15, 0, FLOOR, 25.7, 40, 30)
    for x, y in SHELF_PINS:
        s -= pin(x, y, FLOOR - 1, 4.2, 4.4)
    return s - slanted(BORE_X, BORE_D + 5.8, -9, 9.8) - tilted(box(0, 0, -t / 2, l, w + 1, t + 9))


def pod_lid():
    top = RIM + LID
    s = ex(outline, RIM, LID - LID_EDGE)
    s += add(ex(grow(outline, -(a - (top - LID_EDGE))), a, b - a) for a, b in steps(top - LID_EDGE, top))
    s -= ex(rr(PANEL[0] + 1.4, PANEL[1] + 1.4, 1).translate((PANEL_X, 0)), top - RECESS, 9)
    # Pocket over the patch: leaves a 2.4 roof. Nothing is bonded to it.
    s -= ex(rr(24, 31, 2).translate((-56.5, 0)), RIM - 1, 1 + LID - 2.4)
    # P124 pads: 15.5 from a short edge, 26 to 44 from a long edge, either way round.
    s -= box(PANEL_X + PANEL[0] / 2 - 15.5, 0, RIM - 1, 8, 28, 9)
    for x, y in LID_SCREWS:
        s -= pin(x, y, RIM - 1, CLEAR_D, 20) + pin(x, y, top - 2.2, HEAD_D, 9)
    return s - ex(logo(13).translate((-56.5, 0)), top - 0.6, 2)


def saddle(radius):
    """Neck-side clamp. Its arch is wider than any neck it meets, so the middle
    touches first and the edges never dig in."""
    t = STRAP_T
    ears = add(dot(x, y, 6.2) for x, y in MOUNT)
    shape = rr(56, 76, 10) + ears.hull() - rr(200, STRAP_W + 1, 0.1) + rr(58, 76, 10)
    shape = grow(grow(grow(grow(shape, 3), -3), -3), 3)          # no sharp corner toward the animal
    solid = []
    for k in np.linspace(0, np.pi / 2, 7):                     # 2.4 round toward the animal
        inset, drop = 2.4 * (1 - np.cos(k)), 2.4 * (1 - np.sin(k))
        arch = M.cylinder(400, radius, quality=1024).translate((0, 0, -200)).rotate((90, 0, 0)).translate((0, 0, -t - RIDE - radius + drop))
        solid.append(ex(grow(shape, -inset), -t - 16, 16) - arch)
    s = add(solid)
    for sx in (-1, 1):                                           # strap leaves over a chamfer
        for a, b in steps(0, 2.0):
            s -= box(sx * (29 - 2.0 + a + 5), 0, -t - (b), 10, STRAP_W + 1, b - a)
    for x, y in MOUNT:
        s -= pin(x, y, -t - 30, CLEAR_D, 40) + pin(x, y, -t - SEAT - 30, HEAD_D, 30)
    return s


def throat_shoe():
    """Tray for flat bar. The strap and saddle close it, so it has no lid."""
    depth = BARS * BAR[2] + 0.4
    top = depth + SHOE_FLOOR
    shape = rr(BAR[0] + 6, BAR[1] + 6, 5) + add(dot(x, y, 4.8) for x, y in MOUNT)
    shape = grow(grow(shape, 5), -5)
    s = chamfer(shape, 0, top, 2.4).mirror((0, 0, 1)).translate((0, 0, top))
    s -= ex(rr(BAR[0] + 1, BAR[1] + 1, 1), -1, depth + 1)
    for x, y in MOUNT:
        s -= pin(x, y, -1, INSERT_D, INSERT_L + 1.5)
    for x, y in product((-17, 17), (-40, 40)):                 # drains, lowest point when worn
        s -= pin(x, y, 0, 5, 40)
    return s - ex(logo(26), top - 0.6, 2)


def bridge():
    """Half of the TPU sleeve; two meet on the ridge. The strap runs in the wide slot, the cable in the hump above it.
    Drawn flat along X; the strap bends it over the ridge."""
    t, w, h = SLEEVE_T, STRAP_W + 1.0, STRAP_T + 0.5
    def tube(e):                                                # cross-section in Y, Z
        slot = CS.square((w + 2 * e, h + 2 * e), True).translate((0, -h / 2))
        hump = (dot(0, 2.6, 4.0 + e) + dot(5, -1, 1.5 + e) + dot(-5, -1, 1.5 + e)).hull()
        return slot + hump
    s = tube(t) - tube(0)
    s = s.extrude(SLEEVE_L)                                     # printed standing up
    for x, y in product((6, SLEEVE_L - 6), (-18, -14, 14, 18)):   # sew through these into the strap
        s -= M.cylinder(12, 0.9, quality=24).rotate((90, 0, 0)).translate((y, 6, x))
    return s


# name: (shape, printed per collar, flip onto its print face)
PARTS = {
    "PodBody": (pod_body(), 2, False),
    "PodLid": (pod_lid(), 2, False),
    "PodSaddle": (saddle(ARCH_POD), 2, True),
    "PatchShelf": (patch_shelf(), 1, False),
    "Bridge": (bridge(), 2, False),
    "ThroatShoe": (throat_shoe(), 1, True),
    "ThroatSaddle": (saddle(ARCH_THROAT), 1, True),
}


def seal_coupons():
    """One corner of the pod rim and lid: groove, cord bend, insert and screw."""
    corner = box(-HX + 14.13, -HY + 14.13, RIM - 8.9, 38, 38, 40)
    return {"SealCornerBody": PARTS["PodBody"][0] ^ corner, "SealCornerLid": PARTS["PodLid"][0] ^ corner}


# ------------------------------------------------------------- bought parts
def cues():
    """Same in both pods."""
    bz, hz = FLOOR + 3.6 + 0.01, FLOOR + 3.0 + 0.01
    return {
        "buzzer": (box(*BUZZER, bz, 25.4, 25.4, 1.6) - add(pin(BUZZER[0] + sx * 10.16, BUZZER[1] + sy * 10.16, 0, 3.3, 20)
                   for sx, sy in product((-1, 1), repeat=2))) + box(*BUZZER_PORT, bz - 2.5, 9, 9, 2.6),
        "haptic": box(*HAPTIC, hz, 25.8, 17.8, 4.6),
        "motor": pin(*MOTOR, FLOOR + 0.01, 10, 2.9),
        "panel": box(PANEL_X, 0, RIM + LID - RECESS + 0.4, *PANEL),
        "vent": pin(*VENT, -5.3, 10, 5.2) + pin(*VENT, 0, 5.1, 7),
        "cable": slanted(BORE_X, CABLE, -4, 9),
    }


def left_contents():
    """Tracker pod. Heights from hardware/carrier/SPEC.md section 8."""
    bz = DECK + CARRIER[2]

    def board(x0, y0, x1, y1, z0, z1):
        a, b = on_carrier(x0, y0), on_carrier(x1, y1)
        return box((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z0, abs(b[0] - a[0]), abs(b[1] - a[1]), z1 - z0)

    return {
        "carrier": board(0, 0, 65, 58.5, DECK, bz),
        "sockets": board(1.5, 1, 64, 57, bz + 0.01, bz + 11),
        "kit": board(2.23, 0.5, 22.55, 56.38, bz + 11.01, bz + 11 + 1.0 + 3.26) + board(7.9, -1, 16.9, 1, bz + 12, bz + 15.26),
        "m10s": board(26.5, 2.5, 64.6, 32.98, bz + 11.01, bz + 17),
        "sma": board(64.61, 14.24, 74.6, 21.24, bz + 9.5, bz + 17),       # 6.1 jack + short adapter
        "imu": board(26.5, 33.5, 51.9, 51.28, bz + 11.01, bz + 17),
        "harness_plug": board(65.01, 35, 73, 57, bz, bz + 6),
        "cue_plugs": board(25.5, 58.51, 50.5, 66.0, bz, bz + 4),
        "patch": tilted(box(0, 0, -PATCH[2] / 2 + 0.01, *PATCH)),
        "lte": box(LTE_X, HY - WALL - 0.51, 4.5, *LTE),
        **cues(),
    }


def right_contents():
    return {
        "pack": box(0, 0, DECK + 0.5, *PACK),
        "spare": box(-57.0, 0, 13.0, *SPARE),
        **cues(),
    }


def throat_contents():
    return {"steel": box(0, 0, 0.2, BAR[0], BAR[1], BARS * BAR[2])}


def screw(x, y, head_z, length, d=3.0):
    """Button-head screw; head_z is the bearing face, shank runs along +Z or -Z."""
    s = 1 if length > 0 else -1
    shank = pin(x, y, min(head_z, head_z + length), d, abs(length))
    return shank + pin(x, y, head_z - 1.65 if s > 0 else head_z, 5.7, 1.65)


def lid_screws():
    return add(screw(x, y, RIM + LID - 2.2, -8) for x, y in LID_SCREWS)


def clamp_screws(t=STRAP_T):
    return add(screw(x, y, -t - SEAT, 12) for x, y in MOUNT)


def mesh(s):
    a = s.to_mesh()
    return tm.Trimesh(a.vert_properties[:, :3], a.tri_verts)


def bed(s, flip=False):
    s = s.simplify(0.008)                                        # merge edges too short for STL checks
    a = mesh(s.rotate((180, 0, 0)) if flip else s)
    a.apply_translation(-a.bounds.mean(axis=0) * [1, 1, 0] - [0, 0, a.bounds[0, 2]])
    return a


def export():
    jobs = {k: (s, flip) for k, (s, _, flip) in PARTS.items()}
    jobs.update({"coupons/" + k: (s, False) for k, s in seal_coupons().items()})
    for name, (s, flip) in jobs.items():
        path = OUT / (name + ".stl")
        path.parent.mkdir(parents=True, exist_ok=True)
        bed(s, flip).export(path)
        r = tm.load(path)
        print(f"{name:22s} {r.extents.round(1)} bodies {r.body_count} solid {r.volume * .00127:6.1f} g  tris {len(r.faces)}")
        assert r.is_volume and r.body_count == 1 and r.area_faces.min() > 0, name


if __name__ == "__main__":
    export()
