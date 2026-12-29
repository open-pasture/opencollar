"""Crest 10A. Printed parts and the bought parts they hold. All dimensions in mm.

Pod frame, shared by every module: X follows the strap, Y follows the animal's
spine (across the strap), +Z points away from the neck. Z = 0 is the module's
outside floor, and the strap lies flat against it from Z = -STRAP_T to 0.

    python -B crest.py        writes ../stl, each part on its print face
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
MOUNT = list(product((-31, 31), (-32, 32)))   # crest and throat clamp screws
SEAT = 4.0                        # plastic under a clamp screw head

# --------------------------------------------------------------- crest pod
HX, HY, R = 44.0, 87.0, 11.0      # half width, half length, corner radius
FLOOR, WALL, RIM, LID = 2.6, 2.6, 26.6, 5.6
DECK = 7.0                        # top of every post: carrier and pack sit here
LAND, GROOVE_W, GROOVE_D, INNER = 1.6, 2.9, 1.5, 1.5     # 2 mm cord face seal
LID_EDGE = 1.6                    # chamfer on the lid's top edge
LID_SCREWS = [(sx * 36.6, sy * 79.6) for sx in (-1, 1) for sy in (-1, 1)] + [(-38.2, -8), (38.2, -8)]

CARRIER = (65.0, 58.5, 1.6)       # hardware/carrier rev A3; its x runs along +Y here
CARRIER_Y0 = -76.0                # the Kit's edge, at the LTE end


def on_carrier(cx, cy):
    """Carrier board coordinates (layout.py, y down) to pod X, Y."""
    return cy - CARRIER[1] / 2, CARRIER_Y0 + cx


CARRIER_HOLES = [on_carrier(*p) for p in ((12.39, 24.5), (12.39, 47.0), (62.06, 5.04), (62.06, 30.44))]
PACK = (69.0, 37.0, 18.0)         # Adafruit 354, 2 x 18650, 4400 mAh
PACK_Y = 25.4
PATCH = (35.0, 35.0, 7.0)         # 1575R-A module, est from the desk photo
PATCH_Y, PATCH_Z = 62.0, 18.4
PANEL = (66.0, 113.0, 3.1)        # Voltaic P124, long side along the spine
PANEL_Y, RECESS = -17.65, 3.4
LTE = (45.0, 1.0, 12.0)
GLAND = (-1.0, 8.6, 7.0)          # y, z, bore: a JST-SH plug passes, then silicone
EAR_AT = 120.0                    # strap length from the crest centre to each ear pod
VENT = (0.0, PATCH_Y)             # M6 x 0.75 ePTFE vent, tap drill 5.2

# ------------------------------------------------------------------ throat
BAR = (50.8, 101.6, 6.35)         # 2 x 1/4 in mild steel flat bar, 4 in long
BARS = 3                          # sets the balance: verify.py checks the ratio
SHOE_FLOOR = 2.4
STEEL = 7.85e-3

# --------------------------------------------------------------- ear pods
EAR_IN = (36.8, 46.0, 8.6)
EAR_FLOOR, EAR_LID, EAR_BOLT = 2.4, 2.0, 31.0
KEEPER = 5.0
BUZZER = (4.0, -10.0)             # SparkFun BOB-24474 board centre, under the sound port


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


# ----------------------------------------------------------- crest geometry
outline = rr(2 * HX, 2 * HY, R)
# The seal runs inside every screw: no fastener passes through the sealed volume.
seal = grow(outline, -LAND) - add(dot(x, y, 3.6) for x, y in LID_SCREWS)
seal = grow(grow(grow(grow(seal, -7), 7), 3), -3)         # round it for the cord
groove = seal - grow(seal, -GROOVE_W)
cord = grow(seal, -GROOVE_W / 2)
opening = grow(seal, -(GROOVE_W + INNER))
inside = grow(outline, -WALL)


def crest_body():
    # Cavity in steps. The rim and the insert columns grow out of the wall at 45
    # degrees, so nothing inside needs support.
    rim0, col0 = RIM - 3.4, RIM - INSERT_L - 1.9
    cols = inside - add(dot(x, y, 4.0) for x, y in LID_SCREWS)
    cavity = []
    for a, b in steps(FLOOR, RIM):
        s = inside
        s = s ^ grow(opening, max(0, rim0 - a)) ^ grow(cols, max(0, col0 - a))
        s = grow(grow(s, 0.05), -0.05).simplify(0.01)   # leave no crumbs under 0.1 wide
        cavity.append(ex(s, a, b - a + 1e-3))
    s = chamfer(outline, 0, RIM, 3.6) - add(cavity) - ex(groove, RIM - GROOVE_D, 5)
    for x, y in LID_SCREWS:
        s -= pin(x, y, RIM - 6.0, INSERT_D, 9)
    posts = []
    for x, y in MOUNT:
        posts.append(pin(x, y, FLOOR - 0.5, 8.6, DECK - FLOOR + 0.5))
    for x, y in CARRIER_HOLES:
        posts.append(pin(x, y, FLOOR - 0.5, 8.0, DECK - FLOOR + 0.5))
    for y in (PACK_Y - 12, PACK_Y + 14):                    # pack rails
        posts.append(box(0, y, FLOOR - 0.5, 50, 2.4, DECK - FLOOR + 0.5))
    for sx, y in product((-1, 1), (PACK_Y - 8, PACK_Y + 10)):   # pack end stops
        posts.append(box(sx * 38.0, y, FLOOR - 0.5, 5.2, 2.4, 18))
    for y in (PACK_Y - PACK[1] / 2 - 1.2, PACK_Y + PACK[1] / 2 + 1.2):   # pack side stops
        for x in (-24, 24):
            posts.append(box(x, y, FLOOR - 0.5, 12, 1.4, 12))
    for sx, y in product((-1, 1), (PATCH_Y - 11, PATCH_Y + 13)):  # patch shelf, lips in X
        posts.append(box(sx * 16.2, y, FLOOR - 0.5, 6.4, 8, PATCH_Z - FLOOR + 0.5))
        posts.append(box(sx * 18.7, y, PATCH_Z - 1, 1.4, 8, 5))
    gy, gz, gd = GLAND
    for sx in (-1, 1):                                         # cable glands
        x = sx * (HX - 5.0)
        posts.append(M.cylinder(8.0, 5.6, quality=48).translate((0, 0, -4)).rotate((0, 90, 0)).translate((x, gy, gz)))
        posts.append(box(x, gy, FLOOR - 0.5, 8, 11.2, gz - FLOOR + 0.5))
    posts.append(pin(*VENT, FLOOR - 0.5, 14, 5.2 - FLOOR + 0.5))
    s += add(posts) ^ ex(grow(outline, -0.8), 0, RIM - 0.5)
    for x, y in MOUNT:
        s -= pin(x, y, -1, INSERT_D, INSERT_L + 1)
    for x, y in CARRIER_HOLES:
        s -= pin(x, y, DECK - 5.2, INSERT_D, 9)
    for sx in (-1, 1):
        s -= M.cylinder(24, gd / 2, quality=48).translate((0, 0, -12)).rotate((0, 90, 0)).translate((sx * HX, gy, gz))
    s -= pin(*VENT, -1, 5.2, 9) + M.cylinder(1.7, 4.3, 2.6, quality=48).translate((*VENT, 0))
    return s


def crest_lid():
    top = RIM + LID
    s = ex(outline, RIM, LID - LID_EDGE)
    s += add(ex(grow(outline, -(a - (top - LID_EDGE))), a, b - a) for a, b in steps(top - LID_EDGE, top))
    s -= ex(rr(PANEL[0] + 1.4, PANEL[1] + 1.4, 1).translate((0, PANEL_Y)), top - RECESS, 9)
    # Air pocket over the patch: leaves a 2.8 roof. Nothing is bonded to it.
    s -= ex(rr(37, 35, 3).translate((0, PATCH_Y)), RIM - 1, 1 + LID - 2.8)
    # P124 pads: 15.5 from a short edge, 26 to 44 from a long edge, either way round.
    s -= box(0, PANEL_Y - PANEL[1] / 2 + 15.5, RIM - 1, 28, 8, 9)
    for x, y in LID_SCREWS:
        s -= pin(x, y, RIM - 1, CLEAR_D, 20) + pin(x, y, top - 2.2, HEAD_D, 9)
    return s - ex(logo(13).translate((0, PATCH_Y)), top - 0.6, 2)


def saddle():
    """Neck-side clamp for the crest pod and the throat weight. The arch is wider
    than the crest it sits on (52 to 90 radius), so its edges never dig in."""
    t = STRAP_T
    ears = add(dot(x, y, 6.2) for x, y in MOUNT)
    shape = rr(56, 76, 10) + ears.hull() - rr(200, STRAP_W + 1, 0.1) + rr(58, 76, 10)
    shape = grow(grow(grow(grow(shape, 3), -3), -3), 3)          # no sharp corner toward the animal
    solid = []
    for k in np.linspace(0, np.pi / 2, 7):                     # 2.4 round toward the animal
        inset, drop = 2.4 * (1 - np.cos(k)), 2.4 * (1 - np.sin(k))
        arch = M.cylinder(400, 90, quality=512).translate((0, 0, -200)).rotate((90, 0, 0)).translate((0, 0, -t - 3.6 - 90 + drop))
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


ear_shape = (rr(42, 51, 8) + dot(0, EAR_BOLT, 5.6) + dot(0, -EAR_BOLT, 5.6)).hull()
ear_top = EAR_FLOOR + EAR_IN[2] + EAR_LID


def ear_body():
    s = chamfer(ear_shape, 0, ear_top, 2.0)
    s -= ex(rr(EAR_IN[0], EAR_IN[1], 2), EAR_FLOOR, 30)
    s -= ex(rr(EAR_IN[0] + 2.4, EAR_IN[1] + 2.4, 5.2), ear_top - EAR_LID, 9)
    for y in (-21, 0, 5, 19.5):                                   # board rails, motor below
        s += box(4, y, EAR_FLOOR - 0.5, 24, 1.6, 3.7)
    for y in (-EAR_BOLT, EAR_BOLT):
        s -= pin(0, y, -1, INSERT_D, 8)
    bore = M.cylinder(12, 3.5, quality=48).rotate((0, 90, 0)).translate((-26, 0, EAR_FLOOR + 4.4))
    return s - bore


def ear_lid():
    s = ex(rr(EAR_IN[0] + 2.0, EAR_IN[1] + 2.0, 5), ear_top - EAR_LID, EAR_LID)
    s -= pin(*BUZZER, ear_top - EAR_LID - 1, 14, 1.6)          # seat for the acoustic membrane
    for x, y in [(0, 0)] + [(4 * np.cos(a), 4 * np.sin(a)) for a in np.arange(6) * np.pi / 3]:
        s -= pin(BUZZER[0] + x, BUZZER[1] + y, ear_top - 5, 2.0, 9)
    return s


def ear_keeper():
    shape = (dot(0, EAR_BOLT, 6) + dot(0, -EAR_BOLT, 6) + rr(22, 40, 6)).hull()
    s = add(ex(grow(shape, -2 * (1 - np.cos(k))), -STRAP_T - KEEPER + 2 * (1 - np.sin(k)), KEEPER - 2 * (1 - np.sin(k)))
            for k in np.linspace(0, np.pi / 2, 6))
    for y in (-EAR_BOLT, EAR_BOLT):
        s -= pin(0, y, -20, CLEAR_D, 30) + pin(0, y, -STRAP_T - 23, HEAD_D, 20)
    return s


# name: (shape, printed per collar, flip onto its print face)
PARTS = {
    "CrestBody": (crest_body(), 1, False),
    "CrestLid": (crest_lid(), 1, False),
    "Saddle": (saddle(), 2, True),
    "ThroatShoe": (throat_shoe(), 1, True),
    "EarBody": (ear_body(), 2, False),
    "EarLid": (ear_lid(), 2, True),
    "EarKeeper": (ear_keeper(), 2, True),
}


def seal_coupons():
    """One corner of the crest rim and lid: groove, cord bend, insert and screw."""
    corner = box(-24, -67, RIM - 9.6, 38, 38, 40)
    return {"SealCornerBody": PARTS["CrestBody"][0] ^ corner, "SealCornerLid": PARTS["CrestLid"][0] ^ corner}


# ------------------------------------------------------------- bought parts
def crest_contents():
    """Envelopes in the crest pod. Heights from hardware/carrier/SPEC.md section 8."""
    bz = DECK + CARRIER[2]

    def board(x0, y0, x1, y1, z0, z1):
        a, b = on_carrier(x0, y0), on_carrier(x1, y1)
        return box((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z0, abs(b[0] - a[0]), abs(b[1] - a[1]), z1 - z0)

    c = {
        "carrier": board(0, 0, 65, 58.5, DECK, bz),
        "sockets": board(1.5, 1, 64, 57, bz + 0.01, bz + 11),
        "kit": board(2.23, 0.5, 22.55, 56.38, bz + 11.01, bz + 11 + 1.0 + 3.26) + board(7.9, -1, 16.9, 1, bz + 12, bz + 15.26),
        "m10s": board(26.5, 2.5, 64.6, 32.98, bz + 11.01, bz + 17),
        "sma": board(64.61, 14.24, 74.6, 21.24, bz + 9.5, bz + 17),       # 6.1 jack + short plug
        "imu": board(26.5, 33.5, 51.9, 51.28, bz + 11.01, bz + 17),
        "harness_plug": board(65.01, 35, 73, 57, bz, bz + 6),
        "cue_plugs": board(25.5, 58.51, 50.5, 66.0, bz, bz + 4),
        "pack": box(0, PACK_Y, DECK + 0.5, *PACK),
        "patch": box(0, PATCH_Y, PATCH_Z + 0.01, *PATCH),
        "lte": box(0, -(HY - WALL) + 0.5 + 0.01, 6.5, *LTE),
        "panel": box(0, PANEL_Y, RIM + LID - RECESS + 0.4, *PANEL),
        "vent": pin(*VENT, -5.3, 10, 5.2) + pin(*VENT, 0, 5.1, 7),
    }
    for i, (sx, a) in enumerate(((1, -1), (-1, -1))):
        gy, gz, _ = GLAND
        c["cue_cable%d" % i] = M.cylinder(12, 1.8, quality=24).translate((0, 0, -6)).rotate((0, 90, 0)).translate((sx * (HX - 3), gy, gz))
    return c


def throat_contents():
    return {"steel": box(0, 0, 0.2, BAR[0], BAR[1], BARS * BAR[2])}


def ear_contents():
    z = EAR_FLOOR + 3.2 + 0.01
    return {
        "buzzer": box(BUZZER[0], BUZZER[1], z, 25.4, 25.4, 1.6) + box(BUZZER[0], BUZZER[1], z, 9, 9, 4.1),
        "haptic": box(4, 12.1, z, 25.8, 17.8, 4.6),
        "motor": pin(4, 12, EAR_FLOOR + 0.01, 10, 2.7),
    }


def screw(x, y, head_z, length, d=3.0):
    """Button-head screw; head_z is the bearing face, shank runs along +Z or -Z."""
    s = 1 if length > 0 else -1
    shank = pin(x, y, min(head_z, head_z + length), d, abs(length))
    return shank + pin(x, y, head_z - 1.65 if s > 0 else head_z, 5.7, 1.65)


def lid_screws():
    return add(screw(x, y, RIM + LID - 2.2, -8) for x, y in LID_SCREWS)


def clamp_screws(t=STRAP_T):
    return add(screw(x, y, -t - SEAT, 12) for x, y in MOUNT)


def ear_screws(t=STRAP_T):
    return add(screw(0, y, -t - 3.0, 12) for y in (-EAR_BOLT, EAR_BOLT))


def mesh(s):
    a = s.to_mesh()
    return tm.Trimesh(a.vert_properties[:, :3], a.tri_verts)


def bed(s, flip=False):
    s = s.simplify(0.005)                                        # merge edges too short for STL checks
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
