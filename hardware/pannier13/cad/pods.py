"""Pannier 13A electronics pods. Tracker and battery. Millimetres, pod frame of spec.py.

Each pod is a Base (neck side, everything mounts on it), a Shell sized to its own
contents, and a PanelFrame glued on the flat roof round the solar panel. Lid
screws come up from the neck side, outside the seal. The roof has only the wire
slot under the panel's solder pads; the bonded panel covers it.

    python -B pods.py        runs the fit checks, exits 1 if any fails
"""
from itertools import combinations, product
import math
import sys

import manifold3d as m
import numpy as np

from shape import CLEAR_D, CS, HEAD_D, INSERT_D, M, add, bed, box, chamfer, dot, ex, grow, lift, pin, rr, screw, steps
import balance as bal
from spec import (CABLE, CABLE_EDGE_A, CABLE_EDGE_Z, CLAMP, CLAMP_SCREW, COAX, COAX_AT, EXIT, LEAD_GAP, POD_R, POD_X, POD_Y, RIDE, POD_AT, SEAT,
                  STRAP_T, STRAP_W, STRAP_Y)

PODS = ("tracker", "battery")
SIDE = {"tracker": 1, "battery": -1}      # which end of Y holds the cue boards and the cable

# ------------------------------------------------------------- shell and seal
FLOOR, WALL, ROOF = 2.2, 2.0, 1.6
SEAL_Z = 7.0                      # base meets shell: leaves 3 of plastic between the cable groove and the seal
POCKET, POST = 4.4, 5.6           # clamp insert pockets, blind from below, and the posts round them
LAND, GROOVE_W, GROOVE_D = 1.2, 2.9, 1.5          # 2 mm cord face seal, a land each side
RING = 2 * LAND + GROOVE_W        # the opening is this far inside the outline
RIM_T = GROOVE_D + 1.2            # full-width rim, then 45 degrees out to the wall
COL_R, COL_IN = 3.6, 3.3          # lid screw axis to the outside face, and to the groove
COL_T = 5.5                       # pilot depth over an insert 4 long
LID_SCREW = 12.0                  # M3 x 12, head on the flat underside, 5 into the shell
CHAMFER, CORNER_TOP = 2.8, 4.0    # roof edge. The roof's corners are tighter so the panel corners land on it
EDGE = 0.7                        # base edge
_c = POD_R - (POD_R - COL_R) / 2 ** 0.5           # corner screw from each side: inside the round corner
LID_SCREWS = {p: [(sx * (POD_X / 2 - _c), sy * (POD_Y / 2 - _c)) for sx, sy in product((-1, 1), repeat=2)]
              + [(COL_R - POD_X / 2, 34.0 * s), (POD_X / 2 - COL_R, 24.0 * s)] for p, s in SIDE.items()}     # the upper one makes way for the cable

# ----------------------------------------------------------------- solar panel
PANEL = (66.0, 113.0, 3.1)        # Voltaic P124
FRAME_H, PANEL_GAP, BOND = 3.4, 0.4, 0.3          # ring height, gap all round, tape under the panel
PADS = (26.0, 6.0, 41.0)          # roof slot x, y and its Y: pads 26 to 44 from a long edge, 15.5 from a short one

# -------------------------------------------------------------------- tracker
DECK = 5.6                        # 3.4 under the board for solder tails; posts leave 1.2 below their inserts
CARRIER = (65.0, 58.5, 1.6)       # hardware/carrier rev A3
CARRIER_AT = (-31.4, -48.8)       # its 0, 0 corner. The Kit's USB socket hangs 1 mm past the edge toward -X
MODULES = 17.0                    # tallest plugged board above the carrier's top (SPEC.md section 8)
PLUG_ROOM = 5.3                   # beyond the y = 58.5 edge for the Qwiic and panel plugs with their wires turned up
LTE = (42.0, 1.0, 11.0)           # flex antenna on the shell's -Y wall


def on_carrier(cx, cy):
    """Carrier board coordinates (layout.py, y down) to pod X, Y."""
    return CARRIER_AT[0] + cy, CARRIER_AT[1] + cx


CARRIER_HOLES = [on_carrier(*p) for p in ((12.39, 24.5), (12.39, 47.0), (62.06, 5.04), (62.06, 30.44))]

# -------------------------------------------------------------------- battery
PACK = (54.0, 69.0, 18.0)         # Adafruit 353, 6600 mAh, 155 g
PACK_Y, PACK_Z = 16.0, FLOOR + 0.3        # a thin foam pad under it
SPARE = (40.0, 24.0, 13.0)        # free space over the cue boards
STOPS = [(sx * 28.4, y, 2.0, 10.0) for sx, y in product((-1, 1), (-4, 28))] + \
        [(x, y, 8.0, 2.0) for x, y in ((-22, -19.9), (9.5, -19.9), (-14, 51.9), (14, 51.9))]     # x, y, size

# ------------------------------------ cue end, the same in both pods, Y times SIDE
BUZZER, PORT = (-11.2, 43.1), (-11.2, 40.56)      # SparkFun BOB-24474, face down over the floor holes
BUZZER_Z = FLOOR + 3.6
HAPTIC, HAPTIC_Z = (10.8, 43.1), FLOOR + 1.2      # DRV2605L board on two rails
MOTOR = (21.4, 24.0)              # 10 x 2.9 coin motor bonded to the floor by a clamp pocket
VENT = (25.6, 42.0)               # stick-on ePTFE patch inside, over four small holes. Nothing stands out toward the hide
# The leads come in under the upper edge in a groove, bend up through the floor and
# are sealed with silicone. Feed the coax's 3 mm U.FL plug through before the cable.
BEND_X, BEND_R, BEND_A = -33.0, 25.0, 45.0        # where the bend starts, its radius and its angle
SLEEVE_Z = 9.0                    # top of the plastic round the leads
CUP_Z, CUP = 4.6, 1.0             # above this the hole opens to a cup for silicone, this wide round the leads

CLEAR = 0.8                       # tallest content to the roof
ROOF_Z = {"tracker": DECK + CARRIER[2] + MODULES + CLEAR, "battery": PACK_Z + PACK[2] + CLEAR}
TOP = {p: z + ROOF for p, z in ROOF_Z.items()}
HEIGHT = {p: z + FRAME_H for p, z in TOP.items()}


def at(p, xy):
    """Cue-end position in pod p."""
    return xy[0], xy[1] * SIDE[p]


def lead_path(z1=11.0, step=5.0):
    """x, z and angle along the cable: sloping in under the edge, round the bend, then straight up to z1."""
    a = math.radians(CABLE_EDGE_A)
    t = np.radians(np.linspace(CABLE_EDGE_A, BEND_A, round((BEND_A - CABLE_EDGE_A) / step) + 1))
    z0 = CABLE_EDGE_Z + (BEND_X + POD_X / 2) * math.tan(a)
    p = [(-POD_X / 2 - 5, CABLE_EDGE_Z - 5 * math.tan(a), a)]
    p += [(BEND_X + BEND_R * (math.sin(q) - math.sin(a)), z0 + BEND_R * (math.cos(a) - math.cos(q)), q) for q in t]
    x, z, q = p[-1]
    return p + [(x + (z1 - z) / math.tan(q), z1, q)]


def swept(p, section, z1=11.0):
    """Sweep a section, drawn as offset along Y and offset square to the cable, along pod p's lead path."""
    slab = section.extrude(.02).rotate((90, 0, 90))
    cut = [slab.rotate((0, -math.degrees(q), 0)).translate((x, EXIT[p], z)) for x, z, q in lead_path(z1)]
    return add((a + b).hull() for a, b in zip(cut, cut[1:]))


def leads(p, room=0.0):
    """Section of the leads crossing pod p's floor, with room round them."""
    s = dot(0, 0, CABLE / 2 + room)
    return (s + dot(*COAX_AT, COAX / 2 + room)).hull() if p == "tracker" else s


# ------------------------------------------------------------------- 2D shapes
def whole(cs):
    """The main contour only: rounding can leave a crumb or a pinhole."""
    return CS([max(cs.to_polygons(), key=len)])


outline = rr(POD_X, POD_Y, POD_R)
seal, groove, opening = {}, {}, {}
for _p in PODS:
    # The seal runs inside every screw: no fastener passes through the sealed volume.
    s = grow(outline, -LAND) - add(dot(x, y, COL_IN) for x, y in LID_SCREWS[_p])
    s = grow(grow(grow(grow(s, -7), 7), 3), -3)                   # round it for the cord
    seal[_p] = whole(s)
    groove[_p] = seal[_p] - whole(grow(seal[_p], -GROOVE_W))
    opening[_p] = whole(grow(seal[_p], -(GROOVE_W + LAND)))


def section(d):
    """Shell outline d in from the walls, on the way up the roof chamfer."""
    return rr(POD_X - 2 * d, POD_Y - 2 * d, POD_R - (POD_R - CORNER_TOP) * d / CHAMFER)


# --------------------------------------------------------------- printed parts
def base(p):
    s = chamfer(outline, 0, SEAL_Z, EDGE) - ex(opening[p], FLOOR, 9)
    z = FLOOR - 0.5                                               # posts root into the floor
    bx, by = at(p, BUZZER)
    px, py = at(p, PORT)
    hx, hy = at(p, HAPTIC)
    posts = [pin(x, y + STRAP_Y[p], z, 8.0, POST - z) for x, y in CLAMP]
    posts += [pin(bx + sx * 10.16, by + sy * 10.16, z, d, h - z) for sx, sy in product((-1, 1), repeat=2)
              for d, h in ((5.4, BUZZER_Z), (2.9, BUZZER_Z + 2.2))]                    # buzzer on pins, glued
    posts += [ex(dot(px, py, 7.5) - dot(px, py, 5.2), z, 1.5)]    # seat for membrane and foam ring
    posts += [box(hx + d, hy, z, 1.6, 20, HAPTIC_Z - z) for d in (-7, 7)]
    posts += [swept(p, leads(p, CUP + 1.2), 16) ^ ex(opening[p], z, SLEEVE_Z - z)]
    if p == "tracker":
        posts += [pin(x, y, z, 8.0, DECK - z) for x, y in CARRIER_HOLES]
    else:
        posts += [box(x, y, z, l, w, 12 - z) for x, y, l, w in STOPS]
        posts += [box(sx * 31, y, z, 5, 2, SEAL_Z - z) for sx, y in product((-1, 1), (-4, 28))]    # ties to the ring
    s += add(posts) ^ ex(grow(outline, -2), 0, 20)
    for x, y in CLAMP:
        s -= pin(x, y + STRAP_Y[p], -1, INSERT_D, POCKET + 1)
    for x, y in LID_SCREWS[p]:
        s -= pin(x, y, -1, CLEAR_D, 9)
    if p == "tracker":
        for x, y in CARRIER_HOLES:
            s -= pin(x, y, 1.2, INSERT_D, 9)
    for k in range(7):                                            # sound leaves under the pod, out of the rain
        a = k * np.pi / 3
        s -= pin(px + (k > 0) * 3.6 * np.cos(a), py + (k > 0) * 3.6 * np.sin(a), -1, 2.0, 5)
    vx, vy = at(p, VENT)
    s -= add(pin(vx + 2 * sx, vy + 2 * sy, -1, 2.0, 5) for sx, sy in product((-1, 1), repeat=2))
    return s - swept(p, leads(p, LEAD_GAP), 16) - (swept(p, leads(p, CUP), 16) ^ ex(opening[p], CUP_Z, 20))


def shell(p):
    """Rim and insert columns grow in from the wall at 45 degrees, so nothing needs support roof down."""
    roof, top, rim, col = ROOF_Z[p], TOP[p], SEAL_Z + RIM_T, SEAL_Z + COL_T + 1.2
    inside = grow(outline, -WALL)
    cols = inside - add(dot(x, y, COL_IN) for x, y in LID_SCREWS[p])
    cavity = []
    for a, b in steps(SEAL_Z, roof):
        c = inside ^ grow(opening[p], max(0, a - rim)) ^ grow(cols, max(0, a - col))
        d = b - (top - CHAMFER)                                   # keep the wall's thickness square to the chamfer
        c ^= grow(section(max(0, d)), min(-WALL, -WALL * 2 ** 0.5 - min(0, d)))
        cavity.append(ex(grow(grow(c, -0.05), 0.05).simplify(0.01), a - 1e-3, b - a + 1e-3))
    s = ex(outline, SEAL_Z, top - CHAMFER - SEAL_Z)
    s += add(ex(section(b - (top - CHAMFER)), a, b - a) for a, b in steps(top - CHAMFER, top))
    s -= add(cavity) + ex(groove[p], SEAL_Z - 1, GROOVE_D + 1)
    s -= ex(rr(*PADS[:2], 1).translate((0, PADS[2] * SIDE[p])), roof - 1, 9)
    for x, y in LID_SCREWS[p]:
        s -= pin(x, y, SEAL_Z - 1, INSERT_D, COL_T + 1)
    return s


def panel_frame(z=0.0):
    """Glued on the roof. Keeps a cow's rubbing off the panel's edge."""
    bevel = 0.6
    s = ex(section(CHAMFER), z, FRAME_H - bevel)
    s += add(ex(grow(section(CHAMFER), -(b - (FRAME_H - bevel))), z + a, b - a) for a, b in steps(FRAME_H - bevel, FRAME_H, 0.2))
    return s - ex(rr(PANEL[0] + 2 * PANEL_GAP, PANEL[1] + 2 * PANEL_GAP, 0.5), z - 1, 9)


# name: (shape in its pod's frame, printed per collar, flip onto its print face). The frame is drawn at Z = 0.
PARTS = {
    "TrackerBase": (base("tracker"), 1, False),
    "TrackerShell": (shell("tracker"), 1, True),
    "BatteryBase": (base("battery"), 1, False),
    "BatteryShell": (shell("battery"), 1, True),
    "PanelFrame": (panel_frame(), 2, False),
}
SHELLS = {p: {**{p.title() + k: PARTS[p.title() + k][0] for k in ("Base", "Shell")}, "PanelFrame": panel_frame(TOP[p])} for p in PODS}


def coupons():
    """The hardest seal corner of the tracker pod, same tuple as PARTS: two lid screws, the cord's bends and the cable groove."""
    def corner(top):
        return box(20 - POD_X / 2, POD_Y / 2 - 23, 0, 40, 46, top)

    return {"SealCornerBase": (PARTS["TrackerBase"][0] ^ corner(SEAL_Z), 1, False),
            "SealCornerShell": (PARTS["TrackerShell"][0] ^ corner(16.1), 1, True)}


# ---------------------------------------------------------------- bought parts
def cord(p):
    """The 2 mm cord squeezed to the groove's depth, same section area."""
    w, mid = math.pi / GROOVE_D, grow(seal[p], -GROOVE_W / 2)
    return ex(grow(mid, w / 2) - grow(mid, -w / 2), SEAL_Z, GROOVE_D)


def lid_screws(p):
    return add(screw(x, y, 0, LID_SCREW) for x, y in LID_SCREWS[p])


def clamp_screws(p, t=STRAP_T):
    return add(screw(x, y + STRAP_Y[p], -t - SEAT, CLAMP_SCREW) for x, y in CLAMP)


def contents(p):
    bx, by = at(p, BUZZER)
    out = {
        "buzzer": box(bx, by, BUZZER_Z + .01, 25.4, 25.4, 1.6) + box(*at(p, PORT), BUZZER_Z - 2.49, 9, 9, 2.6)
        - add(pin(bx + sx * 10.16, by + sy * 10.16, 0, 3.3, 20) for sx, sy in product((-1, 1), repeat=2)),
        "haptic": box(*at(p, HAPTIC), HAPTIC_Z + .01, 17.8, 25.8, 4.6),
        "motor": pin(*at(p, MOTOR), FLOOR + .01, 10, 2.9),
        "vent": pin(*at(p, VENT), FLOOR + .01, 11, .5),
        "cable": swept(p, dot(0, 0, CABLE / 2)),
        "panel": box(0, 0, TOP[p] + BOND, *PANEL),
    }
    if p == "battery":
        return {**out, "pack": box(0, PACK_Y, PACK_Z, *PACK), "spare": box(0, -44.3, HAPTIC_Z + 4.7, *SPARE)}
    bz = DECK + CARRIER[2]                                        # heights from hardware/carrier/SPEC.md section 8

    def board(x0, y0, x1, y1, z0, z1):
        a, b = on_carrier(x0, y0), on_carrier(x1, y1)
        return box((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z0, b[0] - a[0], b[1] - a[1], z1 - z0)

    return {
        **out,
        "coax": swept(p, dot(*COAX_AT, COAX / 2)),
        "carrier": ex(rr(CARRIER[1], CARRIER[0], 2).translate(on_carrier(CARRIER[0] / 2, CARRIER[1] / 2)), DECK + .01, CARRIER[2] - .01),
        "sockets": board(1.5, 1, 64, 57, bz + .01, bz + 11),
        "kit": board(2.23, .5, 22.55, 56.38, bz + 11.01, bz + 15.26) + board(7.9, -1, 16.9, 1, bz + 12, bz + 15.26),
        "m10s": board(26.5, 2.5, 64.6, 32.98, bz + 11.01, bz + MODULES),
        "sma": board(64.61, 14.24, 75, 21.24, bz + 9.5, bz + MODULES),       # 6.1 jack and the U.FL pigtail's plug
        "imu": board(26.5, 33.5, 51.9, 51.28, bz + 11.01, bz + MODULES),
        "harness_plug": board(65.01, 35, 73, 57, bz, bz + 6),
        "cue_plugs": board(25.5, 58.51, 50.5, 58.5 + PLUG_ROOM, bz + .01, bz + 4),
        "lte": box(0, -POD_Y / 2 + WALL + 1.4, 12.2, *LTE),
    }


# ---------------------------------------------------------------------- checks
def unsupported(a, layer=0.2, reach=0.25, bridge=7.0, ledge=0.8):
    """Area in cm2 a printer must hold up: each layer beyond the one below plus
    reach (just over 45 degrees). Ignores patches held on every side and narrower
    than `bridge`, and ledges with a free edge narrower than `ledge`."""
    s = M(m.Mesh(a.vertices.astype("f"), a.faces.astype("uint32")))
    total, worst, below = 0.0, (0, 0), s.slice(layer / 2)
    for z in np.arange(1.5 * layer, a.bounds[1, 2], layer):
        now = s.slice(float(z))
        over = 0.0
        for patch in (now - grow(below, reach)).decompose():
            w = bridge if (grow(patch, .1) - now).area() < 1e-3 else ledge
            over += grow(grow(patch, -w / 2), w / 2).area()
        total, worst, below = total + over, max(worst, (over, z)), now
    return total / 100, worst[1]


def check():
    failures = []

    def ok(name, good, detail=""):
        print(("PASS " if good else "FAIL ") + name + (f"  {detail}" if detail != "" else ""))
        if not good:
            failures.append(name)

    def overlap(a, b):
        return round((a ^ b).volume(), 3)

    def hits(s, others):
        return [(k, v) for k, x in others.items() if (v := overlap(s, x)) > 1e-3]

    def apart(a, b, limit):
        """2D shapes keep at least limit between them."""
        return (grow(b, limit) ^ a).area() < 1e-3

    for p in PODS:
        b, sh = PARTS[p.title() + "Base"][0], PARTS[p.title() + "Shell"][0]
        things, lids, edge = contents(p), LID_SCREWS[p], outline - grow(outline, -LAND + .02)
        for t in (3.0, 4.0):
            s = {**SHELLS[p], **things, "cord": cord(p), "lid screws": lid_screws(p), "clamp screws": clamp_screws(p, t),
                 "strap": box(0, STRAP_Y[p], -t, POD_X, STRAP_W, t)}
            bad = [(n, k, v) for (n, a), (k, c) in combinations(s.items(), 2) if (v := overlap(a, c)) > 1e-3]
            ok(f"{p}: nothing overlaps, {t:.0f} mm strap", not bad, bad or f"{len(s) * (len(s) - 1) // 2} pairs")
        # The panel and LTE antenna ride on the shell; the vent, cable and coax cross the floor.
        out = {k: x for k, x in things.items() if k not in ("panel", "lte", "vent", "cable", "coax")}
        bad = [(k, v) for k, x in out.items() if (v := overlap(lift(x, 30), b)) > 1e-3]
        ok(f"{p}: every part lifts straight out of the base", not bad, bad or ", ".join(out))
        bad = hits(lift(sh, 30, 75), {k: x for k, x in things.items() if k not in ("panel", "lte")})
        ok(f"{p}: shell lowers straight over every part", not bad, bad or "")
        room = ex(opening[p], SEAL_Z, 40)
        tight = min((round(x.trim_by_plane((0, 0, 1), SEAL_Z).min_gap(ex(outline, SEAL_Z, 40) - room, 5), 2), k) for k, x in out.items()
                    if x.bounding_box()[5] > SEAL_Z)
        ok(f"{p}: parts keep 0.25 from the shell's rim going past", tight[0] >= .25, f"{tight[1]} {tight[0]} mm")
        high = max((x.bounding_box()[5], k) for k, x in out.items() if k != "spare")
        ok(f"{p}: tallest part clears the roof by 0.8", ROOF_Z[p] - high[0] >= .79, f"{high[1]} {ROOF_Z[p] - high[0]:.2f} mm")

        g, bores = groove[p], add(dot(x, y, INSERT_D / 2) for x, y in lids)
        line = sum(np.linalg.norm(np.diff(np.vstack([q, q[:1]]), axis=0), axis=1).sum() for q in grow(seal[p], -GROOVE_W / 2).to_polygons())
        ok(f"{p}: seal is one closed ring", len(g.decompose()) == 1 and g.num_contour() == 2 and opening[p].num_contour() == 1, f"cord {line:.0f} mm")
        ok(f"{p}: seal lands", (g ^ edge).area() < 1e-3 and apart(g, opening[p], LAND - .02), f"{LAND} outside and inside, groove {GROOVE_W} x {GROOVE_D}")
        face = b.slice(SEAL_Z - .05) + bores + add(dot(x, y, CLEAR_D / 2) for x, y in lids)
        ok(f"{p}: base gives the cord and both lands a solid face", (grow(g, LAND - .1) - face).area() < 1e-3)
        ok(f"{p}: lid screws are outside the seal", (seal[p] ^ bores).area() < 1e-6 and apart(g, bores, 1.2), "at least 1.2 between insert and groove")
        ok(f"{p}: lid inserts keep 1.6 to the outside", (grow(bores, 1.55) - outline).area() < 1e-3)
        ring = sorted(lids, key=lambda q: math.atan2(q[1], q[0]))
        run = max(math.dist(a, c) for a, c in zip(ring, ring[1:] + ring[:1]))
        ok(f"{p}: lid screw runs", run <= 91, f"longest {run:.1f} mm")

        clamps = [(x, y + STRAP_Y[p]) for x, y in CLAMP]
        pockets = add(dot(x, y, INSERT_D / 2) for x, y in clamps)
        near = min(math.dist(a, c) for a, c in product(clamps, lids))
        ok(f"{p}: clamp pockets", POST - POCKET >= 1 and (grow(pockets, 1.6) - outline).area() < 1e-3 and near >= 7,
           f"{POST - POCKET:.1f} of plastic over them, {near:.1f} from a lid screw, screw goes {CLAMP_SCREW - SEAT - 3:.0f} into {POCKET:.1f}")
        # Seen from the neck side: a driver on each lid screw, and the leads, miss the saddle and strap.
        saddle = CS.square((POD_X, 69), True).translate((0, STRAP_Y[p]))
        way = swept(p, leads(p, LEAD_GAP))
        holes = way.slice(0)
        heads = add(dot(x, y, HEAD_D / 2) for x, y in lids)
        ok(f"{p}: lid screw heads and a driver miss the saddle", (heads ^ saddle).area() < 1e-6)
        ok(f"{p}: lead groove misses the saddle and the screw heads", (way ^ ex(saddle, -30, 27)).volume() < 1e-3 and apart(holes, heads, .4))
        cover = SEAL_Z - (way ^ (ex(outline - opening[p], -9, 20))).bounding_box()[5]
        ok(f"{p}: plastic between the lead groove and the seal", cover >= 3, f"{cover:.2f} mm, cable bends at {BEND_R / CABLE:.1f} diameters")
        # Hide under the pod with the strap squeezed to 3 mm, from x toward the ridge.
        near = {}
        for k, s, reach in (("cable", things["cable"], -POD_X / 2), ("lid screws", lid_screws(p), POD_X / 2 - COL_R - 3)):
            hide = min(bal.Neck(g).gap(POD_AT, reach) for g in bal.NECKS.values()) + 3 + RIDE
            near[k] = hide + s.bounding_box()[2]
        ok(f"{p}: nothing under the pod touches the hide", near["cable"] >= 2 and min(near.values()) >= 1, ", ".join(f"{k} {v:.1f}" for k, v in near.items()) + " mm away")
        flat = grow(outline, -EDGE)
        ok(f"{p}: lid screw heads sit on the flat underside", (add(dot(x, y, 2.85) for x, y in lids) - flat).area() < 1e-3)
        ok(f"{p}: panel is inside its frame and the roof's flat", (CS.square(PANEL[:2], True) - grow(section(CHAMFER), -1.2)).area() < 1e-3, "at least 1.2 to the edge")

    grams = {}
    for name, (s, _, flip) in {**PARTS, **coupons()}.items():
        a = bed(s, flip)
        over, z = unsupported(a)
        grams[name] = a.volume * .00127
        # Up to 0.2: the crown of the cable groove is a 3 mm bridge with one end open.
        ok(f"{name}: prints without support", over < .2, f"{over:.2f} cm2 of wide bridge or ledge" + (f", worst at z {z:.1f}" if over else ""))
        ok(f"{name}: one clean solid", a.is_volume and a.body_count == 1 and a.area_faces.min() > 0,
           f"{a.extents.round(1)} mm, {a.volume / 1000:.1f} cm3, {grams[name]:.1f} g solid PETG")
    for p in PODS:
        g = sum(grams[k] for k in SHELLS[p])
        ok(f"{p}: printed mass", g <= 88, f"{g:.1f} g solid")
        print(f"     {p} pod {POD_X:.0f} x {POD_Y:.0f} x {HEIGHT[p]:.1f} mm, shell top {TOP[p]:.1f}")
    print("PASS all pod checks" if not failures else "FAILED: " + "; ".join(failures))
    return not failures


if __name__ == "__main__":
    sys.exit(not check())
