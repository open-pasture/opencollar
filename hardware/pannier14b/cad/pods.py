"""Pannier 14B electronics pods. Tracker and battery. Millimetres, pod frame of spec.py.

Each pod is a Base (neck side, everything mounts on it) and a Shell sized to its
own contents. The Shell's roof is a shallow tray that the solar panel is bonded
into. It prints open side down on break-out ribs that are part of the file (RIBS).
The panel hides the face they leave. Lid screws come up from the neck side, outside the seal,
into square nuts that slide in from the side. The cable leaves at the lid joint through a split TPU boot, so a
finished harness is laid in with its plugs on. The roof has only the wire slot
under the panel's solder pads; the bonded panel covers it.

    python -B pods.py        runs the fit checks, exits 1 if any fails
"""
from itertools import combinations, product
import math
import sys

import manifold3d as m
import numpy as np

from shape import CLEAR_D, CS, HEAD_D, M, add, bed, box, chamfer, dot, ex, grow, lift, pin, ribs, rr, screw, steps
import balance as bal
from spec import (CABLE, CABLE_EDGE_A, CABLE_EDGE_Z, CLAMP, CLAMP_SCREW, COAX, COAX_AT, EXIT, LEAD_GAP, NUT_T, NUT_W, POD_R, POD_X, POD_Y, RIDE, POD_AT, SEAT,
                  STRAP_T, STRAP_W, STRAP_Y, TAIL)

PODS = ("tracker", "battery")
SIDE = {"tracker": 1, "battery": -1}      # which end of Y holds the cue boards and the cable

# ------------------------------------------------------------- shell and seal
FLOOR, WALL, ROOF = 2.2, 2.0, 1.6
SEAL_Z = 11.0                     # base meets shell, just above the cable where it crosses the wall
POCKET, POST = 4.7, 5.6           # clamp screw holes, blind from below, and the posts round them
POST_WALL = 1.2                   # plastic round a clamp nut's pocket
CLAMP_NUT = 1.8                   # clamp nut's underside
LAND, GROOVE_W, GROOVE_D = 1.2, 2.5, 1.3          # face seal for a 1.78 mm O-ring, a land each side
ORING, ORING_ID = 1.78, {"-045": 101.32, "-046": 107.67, "-047": 114.02, "-048": 120.37}    # AS568 dash sizes, mm
RING_LOAD, PETG_E = 2.2, 1700.0    # N/mm, the high end for 50A silicone: half of Parker's 5 to 18 lb/in for 70A at 20%, scaled to 27%; MPa, printed, est
RING = 2 * LAND + GROOVE_W        # the opening is this far inside the outline
RIM_T = GROOVE_D + 1.7            # full-width rim, then 45 degrees out to the wall
COL_R, COL_IN = 3.6, 3.3          # lid screw axis to the outside face, and to the groove
COL_T = 5.6                       # screw hole depth in the shell
LID_NUT = 2.8                     # lid nut's underside above the joint: plastic the screw pulls on
LID_SCREW = 16.0                  # M3 x 16, head on the flat underside, 5 into the shell
CHAMFER, CORNER_TOP = 2.8, 4.0    # roof edge. The roof's corners are tighter so the panel corners land on it
EDGE = 0.7                        # base edge
_c = POD_R - (POD_R - COL_R) / 2 ** 0.5           # corner screw from each side: inside the round corner
LID_SCREWS = {p: [(sx * (POD_X / 2 - _c), sy * (POD_Y / 2 - _c)) for sx, sy in product((-1, 1), repeat=2)]
              + [(COL_R - POD_X / 2, 36.0 * s), (POD_X / 2 - COL_R, 24.0 * s)] for p, s in SIDE.items()}     # the upper one makes way for the cable

# ----------------------------------------------------------------- solar panel
PANEL = (66.0, 113.0, 3.1)        # Voltaic P124
TRAY_H, PANEL_GAP, BOND = 4.0, 0.4, 0.64          # tray depth, a whole number of 0.2 layers; gap all round, foam tape under the panel: thick enough for a floor printed on support
TRAY_BEVEL = 0.6                  # outside, at the rim
PADS = (26.0, 6.0, 41.0)          # roof slot x, y and its Y: pads 26 to 44 from a long edge, 15.5 from a short one

# -------------------------------------------------------------------- tracker
DECK = 5.6                        # 3.4 under the board for solder tails; posts leave 1.2 below their screws
CARRIER = (65.0, 58.5, 1.6)       # hardware/carrier rev A3
CARRIER_AT = (-31.4, -48.8)       # its 0, 0 corner. The Kit's USB socket hangs 1 mm past the edge toward -X
MODULES = 17.0                    # tallest plugged board above the carrier's top (SPEC.md section 8)
PLUG_ROOM = 5.3                   # beyond the y = 58.5 edge for the Qwiic and panel plugs with their wires turned up
LTE = (42.0, 1.0, 11.0)           # flex antenna on the shell's -Y wall, its lower edge bent onto the rim's slope


def on_carrier(cx, cy):
    """Carrier board coordinates (layout.py, y down) to pod X, Y."""
    return CARRIER_AT[0] + cy, CARRIER_AT[1] + cx


CARRIER_NUT = 2.2                 # carrier nut's underside; M3 x 5 from above
CARRIER_HOLES = [on_carrier(*p) for p in ((12.39, 24.5), (12.39, 47.0), (62.06, 5.04), (62.06, 30.44))]

# -------------------------------------------------------------------- battery
PACK = (54.0, 69.0, 18.0)         # Adafruit 353, 6600 mAh, 155 g
PACK_Y, PACK_Z = 16.5, FLOOR + 0.4        # a thin foam pad under it
SPARE = (13.5, 18.0, 14.0)        # free space beside the cue boards for the harness plugs and fuse
SPARE_AT = (20.25, -41.0, 5.0)
STOPS = [(sx * 28.4, y, 2.0, 10.0) for sx, y in product((-1, 1), (-4, 28))] + \
        [(x, y, 8.0, 2.0) for x, y in ((-12, -19.4), (9.5, -19.4), (-14, 52.4), (14, 52.4))]     # x, y, size

# ------------------------------------ cue end, the same in both pods, Y times SIDE
BUZZER, PORT = (-7.0, 43.1), (-7.0, 40.56)      # SparkFun BOB-24474, face down over the floor holes
BUZZER_Z = FLOOR + 3.6
HAPTIC_Z = BUZZER_Z + 1.6 + 1.0                   # DRV2605L board taped to the buzzer's back with 1 mm foam tape
PLUG = (7.0, 7.0, 3.1)            # a Qwiic plug past the board's edge with its wires turning: out, wide, high
MOTOR = (21.4, 24.0)              # 10 x 2.9 coin motor bonded to the floor by a clamp pocket
VENT = (25.6, 42.0)               # stick-on ePTFE patch inside, over four small holes. Nothing stands out toward the hide
# The leads cross the wall in a TPU boot that sits in a notch in the base's rim. The O-ring crosses its top.
# The boot opens underneath: press it onto the finished cable, then push it down into the notch. The slit is printed only in
# the tail and the sleeve. Between them it is cut with a blade, so that its faces meet: a printed gap there would leak.
NOTCH_Z = 1.0                     # bottom of the notch
NOTCH = ((-5.2, 4.3), (-6.0, 5.1))        # its sides from the cable toward the strap and away, at the bottom and at the joint
SQUEEZE = 0.15                    # boot is this much bigger than the notch all round, and stands this proud of the joint
FLANGE_X, FLANGE_T, FLANGE_W = -RING, 2.2, 1.6    # inside face it hooks behind, from the pod's upper edge; thickness; overhang
SLEEVE = 7.0                      # inner sleeve that a cable tie squeezes onto mastic tape round the cable
SLEEVE_ROOM, SLEEVE_WALL = 1.6, 1.4               # room for one turn of 1.65 mm tape, wall
TIE = (3.0, 0.7)                  # groove for a 2.5 mm cable tie

CLEAR = 0.8                       # tallest content to the roof
ROOF_Z = {"tracker": DECK + CARRIER[2] + MODULES + CLEAR, "battery": PACK_Z + PACK[2] + CLEAR}
TOP = {p: z + ROOF for p, z in ROOF_Z.items()}
HEIGHT = {p: z + TRAY_H for p, z in TOP.items()}


def at(p, xy):
    """Cue-end position in pod p."""
    return xy[0], xy[1] * SIDE[p]


def lead_z(x):
    """Height of the cable's centre at pod X: straight through the wall at the strap's own slope."""
    return CABLE_EDGE_Z + (x + POD_X / 2) * math.tan(math.radians(CABLE_EDGE_A))


def swept(p, section, x0, x1):
    """Sweep a section, drawn as offset along Y and offset square to the cable, from x0 to x1 along pod p's cable."""
    a = math.radians(CABLE_EDGE_A)
    s = section.extrude((x1 - x0) / math.cos(a)).rotate((90, 0, 90)).rotate((0, -CABLE_EDGE_A, 0))
    return s.translate((x0, EXIT[p], lead_z(x0)))


def leads(p, room=0.0):
    """Section of the leads crossing pod p's wall, with room round them. The battery end is turned round, like its pod."""
    s = dot(0, 0, CABLE / 2 + room)
    return (s + dot(*COAX_AT, COAX / 2 + room)).hull() if p == "tracker" else s


def bores(p, tight=0.1):
    """A round hole for each lead through the wall, a little small. They touch, so the coax goes in through the cable's."""
    s = dot(0, 0, CABLE / 2 - tight)
    return s + dot(*COAX_AT, COAX / 2 - tight) + dot(COAX_AT[0] * .75, COAX_AT[1] * .75, .5) if p == "tracker" else s


def notch(p, over=0.0):
    """Y, Z section of the notch in the base's rim, or of the boot that is `over` bigger."""
    (a, b), (c, d) = NOTCH
    top = SEAL_Z + over
    return CS([[(a - over, NOTCH_Z - over), (b + over, NOTCH_Z - over), (d + over, top), (c - over, top)]])


# ------------------------------------------------------------------- 2D shapes
def whole(cs):
    """The main contour only: rounding can leave a crumb or a pinhole."""
    return CS([max(cs.to_polygons(), key=len)])


outline = rr(POD_X, POD_Y, POD_R)
seal, groove, opening = {}, {}, {}
for _p in PODS:
    # The seal runs inside every screw: no fastener passes through the sealed volume.
    s = grow(outline, -LAND) - add(dot(x, y, COL_IN) for x, y in LID_SCREWS[_p])
    s = grow(grow(grow(grow(s, -5), 5), 3), -3)                   # round it for the O-ring
    seal[_p] = whole(s)
    groove[_p] = seal[_p] - whole(grow(seal[_p], -GROOVE_W))
    opening[_p] = whole(grow(seal[_p], -(GROOVE_W + LAND)))


def section(d):
    """Shell outline d in from the walls, on the way up the roof chamfer."""
    return rr(POD_X - 2 * d, POD_Y - 2 * d, POD_R - (POD_R - CORNER_TOP) * d / CHAMFER)


# --------------------------------------------------------------- printed parts
def nut_pocket(x, y, z, way, reach):
    """Side pocket for an M3 square nut on a screw at x, y. way points out along X; reach is how far the opening is."""
    return box(x + way * (reach - NUT_W / 2) / 2, y, z, reach + NUT_W / 2, NUT_W, NUT_T)


def bridge_steps(x, y, z, up):
    """Two 0.2 mm steps over a nut pocket, so the layers round the screw hole bridge straight across. z is the pocket's last face."""
    return add(box(x, y, z - (k + 1) * .2 if up < 0 else z + k * .2, CLEAR_D, w, .2) for k, w in ((0, NUT_W), (1, CLEAR_D)))


def lid_nut(x, y, slot=True):
    """Lid screw's nut pocket. At a corner it runs out along the diagonal, square to the pod's round face."""
    turn = 45 if abs(y) > POD_Y / 2 - POD_R else 0
    s = nut_pocket(0, 0, SEAL_Z + LID_NUT, 1, 9)
    s = s + bridge_steps(0, 0, SEAL_Z + LID_NUT, -1) if slot else s
    s = s.rotate((0, 0, turn if y > 0 else -turn))
    return (s if x > 0 else s.mirror((1, 0, 0))).translate((x, y, 0))


def clamp_post(p, x, y, room=0.0):
    out = 9.0                                                     # reaches into the wall; trimmed by the outline
    way, half = np.sign(x), NUT_W / 2 + POST_WALL + room
    return box(x + way * (out - half) / 2, y + STRAP_Y[p], FLOOR - .5, out + half, 2 * half, POST - FLOOR + .5 + room)


def base(p):
    s = chamfer(outline, 0, SEAL_Z, EDGE) - ex(opening[p], FLOOR, SEAL_Z)
    z = FLOOR - 0.5                                               # posts root into the floor
    bx, by = at(p, BUZZER)
    px, py = at(p, PORT)
    posts = [clamp_post(p, x, y) for x, y in CLAMP]
    posts += [pin(bx + sx * 10.16, by + sy * 10.16, z, d, h - z) for sx, sy in product((-1, 1), repeat=2)
              for d, h in ((5.4, BUZZER_Z), (2.9, BUZZER_Z + 1.5))]                    # buzzer on pins, a drop of super glue each
    posts += [ex(dot(px, py, 7.5) - dot(px, py, 5.2), z, 1.5)]    # seat for membrane and foam ring
    if p == "tracker":
        posts += [pin(x, y, z, 10.0, DECK - z) for x, y in CARRIER_HOLES]
    else:
        posts += [box(x, y, z, l, w, 12 - z) for x, y, l, w in STOPS]
        posts += [box(sx * 31, y, z, 5, 2, SEAL_Z - z) for sx, y in product((-1, 1), (-4, 28))]    # ties to the ring
    s += add(posts) ^ ex(grow(outline, -2), 0, 20)
    for x, y in CLAMP:
        s -= pin(x, y + STRAP_Y[p], -1, CLEAR_D, POCKET + 1)
        s -= nut_pocket(x, y + STRAP_Y[p], CLAMP_NUT, np.sign(x), 9) + bridge_steps(x, y + STRAP_Y[p], CLAMP_NUT + NUT_T, 1)
    for x, y in LID_SCREWS[p]:
        s -= pin(x, y, -1, CLEAR_D, SEAL_Z + 9)
    if p == "tracker":
        for x, y in CARRIER_HOLES:
            s -= pin(x, y, 1.2, CLEAR_D, 9) + nut_pocket(x, y, CARRIER_NUT, -np.sign(x), 9) + bridge_steps(x, y, CARRIER_NUT + NUT_T, 1)
    for k in range(7):                                            # sound leaves under the pod, out of the rain
        a = k * np.pi / 3
        s -= pin(px + (k > 0) * 3.6 * np.cos(a), py + (k > 0) * 3.6 * np.sin(a), -1, 2.0, 5)
    vx, vy = at(p, VENT)
    s -= add(pin(vx + 2 * sx, vy + 2 * sy, -1, 2.0, 5) for sx, sy in product((-1, 1), repeat=2))
    return s - wall_notch(p)


def wall_notch(p, over=0.0, x0=-POD_X / 2 - 1, inside=0.5):
    """The notch through the whole seal ring, which is wider where it goes round a lid screw."""
    x1 = 14 - POD_X / 2
    cs = notch(p, over)
    if p == "battery":
        cs = cs.mirror((1, 0))
    return cs.extrude(x1 - x0).rotate((90, 0, 90)).translate((x0, EXIT[p], 0)) - ex(grow(opening[p], -inside), -1, 40)


def boot(p):
    """Split TPU boot, drawn in place in its pod. Neck in the notch, flange behind the wall, tail outside, sleeve inside."""
    edge = -POD_X / 2
    inner = edge + RING
    s = wall_notch(p, SQUEEZE, edge + 0.05, 0.05)
    fl = notch(p, FLANGE_W) ^ CS.square((60, SEAL_Z + 1 - FLOOR)).translate((-30, FLOOR + .05))
    fl = fl.mirror((1, 0)) if p == "battery" else fl
    s += fl.extrude(FLANGE_T).rotate((90, 0, 90)).translate((inner + 0.1, EXIT[p], 0)) ^ ex(grow(opening[p], -.05), 0, 40)
    end = inner + 0.1 + FLANGE_T
    skin = grow(leads(p, SLEEVE_ROOM), SLEEVE_WALL)
    s += swept(p, skin, inner + 1, end + SLEEVE) ^ box(0, 0, FLOOR + .05, 200, 200, 60)
    s += swept(p, grow(leads(p, LEAD_GAP), 1.3), edge - TAIL, inner)
    s -= add(clamp_post(p, x, y, .15) for x, y in CLAMP) - wall_notch(p)
    s -= swept(p, leads(p, 0.0), edge - TAIL - 5, edge - .3) + swept(p, bores(p), edge - .31, end + .01)       # snug on the jacket through the wall
    s -= swept(p, leads(p, SLEEVE_ROOM), end, end + SLEEVE + 5)
    s -= add(swept(p, leads(p, SLEEVE_ROOM - k * .2), end - k * .2, end) for k in range(1, 9))       # a cone, so it prints standing
    s -= swept(p, grow(leads(p, SLEEVE_ROOM), SLEEVE_WALL + 2) - grow(leads(p, SLEEVE_ROOM), SLEEVE_WALL - TIE[1]), end + 2.5, end + 2.5 + TIE[0])
    slit = CS.square((0.6, 20)).translate((-0.3, -20))
    s -= swept(p, slit, edge - TAIL - 5, edge - .3) + swept(p, slit, end, end + SLEEVE + 5)      # the wall's part is cut by hand
    return s ^ box(edge - TAIL + 50, EXIT[p], -20, 100, 60, 60)


def shell(p):
    """Rim and screw columns grow in from the wall at 45 degrees, so nothing needs support roof down."""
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
        s -= pin(x, y, SEAL_Z - 1, CLEAR_D, COL_T + 1) + lid_nut(x, y)
    return s + tray_rim(top)


def tray(z, h, room=0.0):
    """The space inside the rim."""
    return ex(rr(PANEL[0] + 2 * PANEL_GAP + 2 * room, PANEL[1] + 2 * PANEL_GAP + 2 * room, 0.5), z, h)


def tray_rim(z):
    """Part of the shell, on its roof at z. Keeps a cow's rubbing off the panel's edge."""
    s = ex(section(CHAMFER), z, TRAY_H - TRAY_BEVEL)
    s += add(ex(grow(section(CHAMFER), -(b - (TRAY_H - TRAY_BEVEL))), z + a, b - a) for a, b in steps(TRAY_H - TRAY_BEVEL, TRAY_H, 0.2))
    return s - tray(z, 9)


def stand(s):
    """A boot turned so that its cable hole is upright and it stands on the sleeve."""
    return s.rotate((0, CABLE_EDGE_A, 0)).rotate((0, 90, 0))


# name: (shape in its pod's frame, printed per collar, flip onto its print face).
PARTS = {
    "TrackerBase": (base("tracker"), 1, False),
    "TrackerShell": (shell("tracker"), 1, True),
    "BatteryBase": (base("battery"), 1, False),
    "BatteryShell": (shell("battery"), 1, True),
    "BootTracker": (boot("tracker"), 1, stand),
    "BootBattery": (boot("battery"), 1, stand),
}
TPU = {"BootTracker", "BootBattery"}
SHELLS = {p: {k: PARTS[k][0] for k in (p.title() + "Base", p.title() + "Shell", "Boot" + p.title())} for p in PODS}
SUPPORTED = {p.title() + "Shell": tray(TOP[p], TRAY_H) for p in PODS}
RIBS = {p.title() + "Shell": ribs(tray(-1, TRAY_H + 1), 8.0).mirror((0, 0, 1)).translate((0, 0, HEIGHT[p])) for p in PODS}     # in the STL, never in the collar


def coupons():
    """The hardest seal corner of the tracker pod, same tuple as PARTS: two lid screws, a pod clamp's nut, the O-ring's bends and the notch for the cable boot."""
    def corner(top):
        return box(20 - POD_X / 2, POD_Y / 2 - 26.5, 0, 40, 53, top)

    return {"SealCornerBase": (PARTS["TrackerBase"][0] ^ corner(SEAL_Z), 1, False),
            "SealCornerShell": (PARTS["TrackerShell"][0] ^ corner(18.1), 1, True),
            "TrayCorner": ((PARTS["TrackerShell"][0] + RIBS["TrackerShell"]) ^ box(22 - POD_X / 2, 22 - POD_Y / 2, ROOF_Z["tracker"], 44, 44, 20), 1, True)}


# ---------------------------------------------------------------- bought parts
def oring(p):
    """The O-ring squeezed to the groove's depth, same section area."""
    w, mid = math.pi * ORING ** 2 / 4 / GROOVE_D, grow(seal[p], -GROOVE_W / 2)
    return ex(grow(mid, w / 2) - grow(mid, -w / 2), SEAL_Z, GROOVE_D)


def ring_length(p):
    """Length of the groove's centre line, where the O-ring lies."""
    return sum(np.linalg.norm(np.diff(np.vstack([q, q[:1]]), axis=0), axis=1).sum() for q in grow(seal[p], -GROOVE_W / 2).to_polygons())


def ring_choice(p):
    """Dash size that goes in with the least stretch, and that stretch."""
    fits = {k: ring_length(p) / (math.pi * (d + ORING)) - 1 for k, d in ORING_ID.items()}
    return min(((v, k) for k, v in fits.items() if v >= 0), default=(math.nan, "none"))


def bow(s, run, strip=12.0):
    """mm that one side wall of a base or shell would bow under RING_LOAD between lid screws a run apart, held level at both.
    Counts a strip of floor or roof."""
    cs = (s ^ box(POD_X / 2 - strip / 2, 0, -5, strip, .02, 60)).rotate((90, 0, 0)).slice(0)
    tri = [np.asarray(q) for q in cs.to_polygons()]
    area = first = second = 0.0
    for q in tri:
        a, b = q, np.roll(q, -1, 0)
        c = a[:, 0] * b[:, 1] - b[:, 0] * a[:, 1]
        area, first = area + c.sum() / 2, first + (c * (a[:, 1] + b[:, 1])).sum() / 6
        second += (c * (a[:, 1] ** 2 + a[:, 1] * b[:, 1] + b[:, 1] ** 2)).sum() / 12
    return RING_LOAD * run ** 4 / (384 * PETG_E * (second - first ** 2 / area))


def lid_screws(p):
    return add(screw(x, y, 0, LID_SCREW) for x, y in LID_SCREWS[p])


def clamp_screws(p, t=STRAP_T):
    return add(screw(x, y + STRAP_Y[p], -t - SEAT, CLAMP_SCREW) for x, y in CLAMP)


def lte():
    """The flex antenna: up the wall from the roof's edge, then 45 degrees in along the slope over the rim."""
    y, z = WALL + .1 - POD_Y / 2, SEAL_Z + RIM_T + RING - WALL + .3       # where the slope meets the wall
    top = TOP["tracker"] - CHAMFER - .9                             # the wall turns in above this
    d, t = (LTE[2] - (top - z)) / 2 ** .5, LTE[1]
    q = [(y, top), (y, z + .1), (y + d, z + .1 - d), (y + d + t * .7, z + .1 - d + t * .7), (y + t, z + .1 + t * .41), (y + t, top)]
    return CS([q]).extrude(LTE[0]).rotate((90, 0, 90)).translate((-LTE[0] / 2, 0, 0))


def contents(p):
    bx, by = at(p, BUZZER)
    out = {
        "buzzer": box(bx, by, BUZZER_Z + .01, 25.4, 25.4, 1.6) + box(*at(p, PORT), BUZZER_Z - 2.49, 9, 9, 2.6)
        - add(pin(bx + sx * 10.16, by + sy * 10.16, 0, 3.3, 20) for sx, sy in product((-1, 1), repeat=2)),
        "haptic": box(bx, by, HAPTIC_Z, 25.8, 17.8, 4.6),
        "buzzer plugs": add(box(bx + sx * (12.7 + PLUG[0] / 2), by, BUZZER_Z - PLUG[2], PLUG[0], PLUG[1], PLUG[2]) for sx in (-1, 1)),
        "haptic plugs": add(box(bx + sx * (12.9 + PLUG[0] / 2), by, HAPTIC_Z + 1.5, PLUG[0], PLUG[1], PLUG[2]) for sx in (-1, 1)),
        "motor": pin(*at(p, MOTOR), FLOOR + .01, 10, 2.9),
        "vent": pin(*at(p, VENT), FLOOR + .01, 11, .5),
        "cable": swept(p, dot(0, 0, CABLE / 2), -POD_X / 2 - TAIL, -22),
        "panel": box(0, 0, TOP[p] + BOND, *PANEL),
    }
    if p == "battery":
        return {**out, "pack": box(0, PACK_Y, PACK_Z, *PACK), "spare": box(*SPARE_AT, *SPARE)}
    bz = DECK + CARRIER[2]                                        # heights from hardware/carrier/SPEC.md section 8

    def board(x0, y0, x1, y1, z0, z1):
        a, b = on_carrier(x0, y0), on_carrier(x1, y1)
        return box((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z0, b[0] - a[0], b[1] - a[1], z1 - z0)

    return {
        **out,
        "coax": swept(p, dot(*COAX_AT, COAX / 2), -POD_X / 2 - TAIL, -22),
        "carrier": ex(rr(CARRIER[1], CARRIER[0], 2).translate(on_carrier(CARRIER[0] / 2, CARRIER[1] / 2)), DECK + .01, CARRIER[2] - .01),
        "sockets": board(1.5, 1, 64, 57, bz + .01, bz + 11),
        "kit": board(2.23, .5, 22.55, 56.38, bz + 11.01, bz + 15.26) + board(7.9, -1, 16.9, 1, bz + 12, bz + 15.26),
        "m10s": board(26.5, 2.5, 64.6, 32.98, bz + 11.01, bz + MODULES),
        "sma": board(64.61, 14.24, 75, 21.24, bz + 9.5, bz + MODULES),       # 6.1 jack and the U.FL pigtail's plug
        "imu": board(26.5, 33.5, 51.9, 51.28, bz + 11.01, bz + MODULES),
        "harness_plug": board(65.01, 35, 73, 57, bz, bz + 6),
        "cue_plugs": board(25.5, 58.51, 50.5, 58.5 + PLUG_ROOM, bz + .01, bz + 4),
        "lte": lte(),
    }


# ---------------------------------------------------------------------- checks
def unsupported(a, layer=0.2, reach=0.25, bridge=7.0, ledge=0.8):
    """Area in cm2 a printer must hold up: each layer beyond the one below plus
    reach (just over 45 degrees). Ignores patches held on two opposite sides and
    narrower than `bridge`, and ledges with a free edge narrower than `ledge`."""
    s = M(m.Mesh(a.vertices.astype("f"), a.faces.astype("uint32")))
    total, worst, below = 0.0, (0, 0), s.slice(layer / 2)
    for z in np.arange(1.5 * layer, a.bounds[1, 2], layer):
        now = s.slice(float(z))
        over = 0.0
        for patch in (now - grow(below, reach)).decompose():
            free = [max((patch.translate(d) - now).area(), (patch.translate((-d[0], -d[1])) - now).area()) for d in ((.1, 0), (0, .1), (.07, .07), (.07, -.07))]
            w = bridge if min(free) < .15 else ledge               # up to 1.5 mm of its edge may hang free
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
            s = {**SHELLS[p], **things, "oring": oring(p), "lid screws": lid_screws(p), "clamp screws": clamp_screws(p, t),
                 "strap": box(0, STRAP_Y[p], -t, POD_X, STRAP_W, t)}
            soft = "Boot" + p.title()                             # squeezed on purpose by the notch and the O-ring
            bad = [(n, k, v) for (n, a), (k, c) in combinations(s.items(), 2) if (v := overlap(a, c)) > 1e-3 and soft not in (n, k)]
            bad += [(soft, k, v) for k, c in s.items() if k != soft and (v := overlap(s[soft], c)) > (90 if k.endswith(("Base", "Shell")) else 4 if k == "oring" else 20 if k in ("cable", "coax") else 1e-3)]
            ok(f"{p}: nothing overlaps, {t:.0f} mm strap", not bad, bad or f"{len(s) * (len(s) - 1) // 2} pairs; the boot is squeezed by {overlap(s[soft], b):.0f} mm3")
        # The panel and LTE antenna ride on the shell; the vent, cable and coax cross the floor.
        out = {k: x for k, x in things.items() if k not in ("panel", "lte", "vent", "cable", "coax")}
        bad = [(k, v) for k, x in out.items() if (v := overlap(lift(x, 30), b)) > 1e-3]
        ok(f"{p}: every part lifts straight out of the base", not bad, bad or ", ".join(out))
        bad = hits(lift(sh, 30, 75), {k: x for k, x in things.items() if k not in ("panel", "lte")})
        ok(f"{p}: shell lowers straight over every part", not bad, bad or "")
        room = ex(opening[p], SEAL_Z, 40)
        tight = min((round(x.trim_by_plane((0, 0, 1), SEAL_Z).min_gap(ex(outline, SEAL_Z, 40) - room, 5), 2), k) for k, x in out.items()
                    if x.bounding_box()[5] > SEAL_Z)
        ok(f"{p}: parts keep 0.2 from the shell's rim going past", tight[0] >= .2, f"{tight[1]} {tight[0]} mm")
        high = max((x.bounding_box()[5], k) for k, x in out.items() if k != "spare")
        ok(f"{p}: tallest part clears the roof by 0.8", ROOF_Z[p] - high[0] >= .79, f"{high[1]} {ROOF_Z[p] - high[0]:.2f} mm")

        g, bores = groove[p], add(dot(x, y, CLEAR_D / 2) for x, y in lids)
        stretch, dash = ring_choice(p)
        ok(f"{p}: seal is one closed ring", len(g.decompose()) == 1 and g.num_contour() == 2 and opening[p].num_contour() == 1, f"{ring_length(p):.0f} mm round")
        ok(f"{p}: a stock O-ring fits", 0 <= stretch <= .04, f"AS568 {dash}, stretched {stretch:.1%}, squeezed {1 - GROOVE_D / ORING:.0%}")
        fill = math.pi * ORING ** 2 / 4 / (GROOVE_W * GROOVE_D)
        ok(f"{p}: O-ring groove is 65 to 90% full", .65 <= fill <= .9, f"{fill:.0%}")
        ok(f"{p}: seal lands", (g ^ edge).area() < 1e-3 and apart(g, opening[p], LAND - .02), f"{LAND} outside and inside, groove {GROOVE_W} x {GROOVE_D}")
        bt = PARTS["Boot" + p.title()][0]
        face = b.slice(SEAL_Z - .05) + bt.slice(SEAL_Z - .05) + bores
        open_ = (grow(g, LAND - .1) - face).area()
        ok(f"{p}: base and boot give the O-ring and both lands a solid face", open_ < .5, f"{open_:.2f} mm2 open")
        # What stays open round the leads, seen along X at places through the wall. The hand cut is taken as closed.
        solids = [b, sh, bt, things["cable"]] + ([things["coax"]] if p == "tracker" else [])
        gate = wall_notch(p, 0, -POD_X / 2 - 1, 0.0)
        paths = [(gate ^ box(x, EXIT[p], 0, .02, 40, SEAL_Z - .01) - add(solids)).volume() / .02 for x in np.arange(1.0, RING - .3, .6) - POD_X / 2]
        ok(f"{p}: boot, cable and coax fill the notch", min(paths) < .15, f"{min(paths):.2f} mm2 open at the tightest place, {max(paths):.2f} at the loosest")
        thick = SEAL_Z - lead_z(-POD_X / 2 + LAND + GROOVE_W) - CABLE / 2 / math.cos(math.radians(CABLE_EDGE_A))
        ok(f"{p}: rubber between the cable and the O-ring", thick >= 1, f"{thick:.2f} mm")
        ok(f"{p}: lid screws are outside the seal", (seal[p] ^ bores).area() < 1e-6 and apart(g, bores, 1.2), "at least 1.2 between screw and groove")
        ring = sorted(lids, key=lambda q: math.atan2(q[1], q[0]))
        run = max(math.dist(a, c) for a, c in zip(ring, ring[1:] + ring[:1]))
        ok(f"{p}: lid screw runs", run <= 94, f"longest {run:.1f} mm")
        full, free = ORING - GROOVE_D, bow(b, run) + bow(sh, run)
        left = [(full - f / (1 + f / full)) / ORING for f in (free, 2 * free)]           # the ring pushes less as the joint opens
        ok(f"{p}: a 50A O-ring stays squeezed 10% or more where the lid bows most", left[0] >= .1, f"{left[0]:.0%} left, a 70A ring only {left[1]:.0%} (est)")
        nuts = add(lid_nut(x, y, False) for x, y in lids)
        solid = ex(outline, SEAL_Z, TOP[p] - SEAL_Z) - sh             # everything that is not shell, inside its outline
        hollow = max(solid.decompose(), key=lambda q: q.volume())
        near = min(q.min_gap(hollow, 5) for q in nuts.decompose())
        ok(f"{p}: lid nut pockets stay out of the sealed space", near >= .8, f"{near:.2f} mm of wall, {LID_NUT} under each nut")
        tip = LID_SCREW - SEAL_Z
        ok(f"{p}: lid screws go right through their nuts and do not bottom", LID_NUT + 1.8 <= tip <= COL_T - .3, f"tip {tip - LID_NUT - 1.8:.1f} past the nut, {COL_T - tip:.1f} spare")

        clamps = [(x, y + STRAP_Y[p]) for x, y in CLAMP]
        near = min(math.dist(a, c) for a, c in product(clamps, lids))
        dry = max((ex(opening[p], FLOOR, 20) - b).decompose(), key=lambda q: q.volume())
        roof = min(nut_pocket(x, y, CLAMP_NUT, np.sign(x), 9).min_gap(dry, 5) for x, y in clamps)
        ends = [CLAMP_SCREW - SEAT - t for t in (3, 4)]
        ok(f"{p}: clamp nut pockets", roof >= .7 and POST - POCKET >= .8 and near >= 6 and max(ends) <= POCKET and min(ends) >= CLAMP_NUT + 1.2,
           f"{roof:.2f} of plastic to the dry side, {near:.1f} from a lid screw, screws end {ends[1]:.1f} to {ends[0]:.1f} up, nut {CLAMP_NUT} to {CLAMP_NUT + 1.8}")
        # Seen from the neck side: a driver on each lid screw misses the saddle and strap.
        saddle = CS.square((POD_X, 69), True).translate((0, STRAP_Y[p]))
        heads = add(dot(x, y, HEAD_D / 2) for x, y in lids)
        ok(f"{p}: lid screw heads and a driver miss the saddle", (heads ^ saddle).area() < 1e-6)
        pull = overlap(bt.translate((-1.5, 0, 0)), b) - overlap(bt, b)          # beyond what the notch squeezes anyway
        push = overlap(bt.translate((0, 0, 1)), sh) - overlap(bt, sh)
        ok(f"{p}: boot cannot be pulled out or lifted", pull > 10 and push > 5, f"{pull:.0f} and {push:.0f} mm3 in the way")
        ok(f"{p}: boot drops into its notch from above", max(overlap(lift(bt, h), b) for h in (1, 2, 4, 6)) < overlap(bt, b) + 5, "rubs no more than it is squeezed")
        # Hide under the pod with the strap squeezed to 3 mm, from x toward the ridge.
        near = {}
        for k, s, reach in (("cable boot", PARTS["Boot" + p.title()][0], -POD_X / 2), ("lid screws", lid_screws(p), POD_X / 2 - COL_R - 3)):
            hide = min(bal.Neck(g).gap(POD_AT, reach) for g in bal.NECKS.values()) + 3 + RIDE
            near[k] = hide + s.bounding_box()[2]
        ok(f"{p}: nothing under the pod touches the hide", near["cable boot"] >= 2 and min(near.values()) >= 1, ", ".join(f"{k} {v:.1f}" for k, v in near.items()) + " mm away")
        flat = grow(outline, -EDGE)
        ok(f"{p}: lid screw heads sit on the flat underside", (add(dot(x, y, 2.85) for x, y in lids) - flat).area() < 1e-3)
        ok(f"{p}: panel is inside its tray and below the rim", (CS.square(PANEL[:2], True) - grow(section(CHAMFER), -1.2)).area() < 1e-3 and BOND + PANEL[2] <= TRAY_H, f"at least 1.2 to the edge, {TRAY_H - BOND - PANEL[2]:.2f} below the rim")
        rim = grow(section(CHAMFER), -TRAY_BEVEL) - rr(PANEL[0] + 2 * PANEL_GAP, PANEL[1] + 2 * PANEL_GAP, 0.5)
        ok(f"{p}: the tray's rim is whole where it meets the print bed", len(rim.decompose()) == 1 and grow(grow(rim, -.55), .55).area() > .9 * rim.area(), f"{rim.area() / 100:.1f} cm2 on the bed")

    grams = {}
    for name, (s, _, flip) in {**PARTS, **coupons()}.items():
        a = bed(s, flip)
        over, z = unsupported(bed(s + SUPPORTED[held], flip) if (held := "TrackerShell" if name == "TrayCorner" else name) in SUPPORTED else a)
        grams[name] = a.volume * .00127
        ok(f"{name}: prints without support" + (" but its own ribs" if name in SUPPORTED else ""), over < .2, f"{over:.2f} cm2 of wide bridge or ledge" + (f", worst at z {z:.1f}" if over else ""))
        if name in RIBS:
            a, r = bed(s + RIBS[name], flip), RIBS[name]
            loose = (r ^ s).volume()
            ok(f"{name}: ribs stand clear of the part but for their tabs", loose < 12 and (r ^ SUPPORTED[name]).volume() > .95 * r.volume(), f"{r.volume() * .00127:.1f} g to break out, {loose:.1f} mm3 in the tabs")
        ok(f"{name}: one clean solid", a.is_volume and a.body_count == 1 and a.area_faces.min() > 0,
           f"{a.extents.round(1)} mm, {a.volume / 1000:.1f} cm3, {grams[name]:.1f} g solid")
    for p in PODS:
        g = sum(grams[k] for k in SHELLS[p])
        ok(f"{p}: printed mass", g <= 95, f"{g:.1f} g solid")
        print(f"     {p} pod {POD_X:.0f} x {POD_Y:.0f} x {HEIGHT[p]:.1f} mm, shell top {TOP[p]:.1f}")
    print("PASS all pod checks" if not failures else "FAILED: " + "; ".join(failures))
    return not failures


if __name__ == "__main__":
    sys.exit(not check())
