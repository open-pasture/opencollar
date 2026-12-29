"""R1 platform electronics pods, from Pannier 15A. Tracker and battery. Millimetres, pod frame of spec.py.

What goes inside is the table in parts.py. This file is the plastic, the seal and the checks.

Each pod is a Base (neck side, everything mounts on it) and a Shell sized to its
own contents. The Shell's roof is one flat face that prints on the plate, so nothing has to hold it up. The solar
panel is stuck to it with the maker's own gasket, just inside four corner marks engraved in the face. No other part holds it.
Lid screws come up from the neck side, outside the seal,
into square nuts that slide in from the side. The cable leaves at the lid joint through a split TPU boot, so a
finished harness is laid in with its plugs on. The roof has only the wire slot
under the panel's solder pads; the bonded panel covers it.

The tracker's Shell has a nose on its upper edge with a sloped slot for the GNSS patch. The pods lean 41 to 59
degrees and the slot leans 50 the other way, so the patch faces within 9 degrees of straight up. The patch
slides in from below, outside the seal, and its thin lead goes through a hole into the pod.

    python -B pods.py        runs the fit checks, exits 1 if any fails
"""
from itertools import combinations, product
import math
import sys

import manifold3d as m
import numpy as np

from shape import CLEAR_D, CS, HEAD_D, M, add, bed, box, chamfer, dot, ex, grow, lift, pin, rr, screw, steps
import balance as bal
import loadout
from spec import (CABLE, CABLE_EDGE_A, CABLE_EDGE_Z, CLAMP, CLAMP_SCREW, EXIT, LEAD_GAP, NUT_T, NUT_W, PATCH, POD_R, POD_X, POD_Y, RIDE, POD_AT, SEAT,
                  STRAP_T, STRAP_W, STRAP_Y, TAIL)

PODS = ("tracker", "battery")
SIDE = {"tracker": 1, "battery": -1}      # which end of Y the cable and the free end are at

# ------------------------------------------------------------- shell and seal
FLOOR, WALL, ROOF = 2.2, 2.0, 1.6
EXTRA = 1.6
SHELL_WALL = {"tracker": 2.0, "battery": 2.0}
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
              + [(COL_R - POD_X / 2, 37.6 * s), (POD_X / 2 - COL_R, 24.0 * s)] for p, s in SIDE.items()}     # the upper one makes way for the cable

# ----------------------------------------------------------------- solar panel
PANEL = (66.0, 113.0, 3.1)        # Voltaic P124 drawing R4G: 66 and 113 +-0.5, 2.8 +0.3 -0.5
PANEL_TOL = 0.5                   # the most a panel's length and width exceed that
GASKET = (64.0, 111.0, 38.0, 89.0)                # Voltaic G108 drawing R1B, 3M VHB 5952: outside, then window, +-0.2
BOND = 1.1                        # its thickness, +-10%
MARK = (0.4, 0.8, 0.4, 14.0)      # corner marks in the roof's face: from the panel's nominal edge, width, depth in whole layers, length of each arm
PADS = (26.0, 6.0, 39.0)          # roof slot x, y and its Y: right under the pads, which are 15.5 to 19.5 from a short edge. 2.5 mm to the gasket's window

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


SMA_AT, SMA_Z = (on_carrier(0, 17.74)[0], on_carrier(64.61, 0)[1]), DECK + CARRIER[2] + 11 + 1.6 + .65        # GNSS breakout's jack
SMA_ROOM = (10.6, 15.5, 0.8)      # recess in the roof's underside over the plug's nut. 0.8 of roof is left under the bonded panel
CARRIER_NUT = 2.2                 # carrier nut's underside; M3 x 5 from above
CARRIER_HOLES = [on_carrier(*p) for p in ((12.39, 24.5), (12.39, 47.0), (62.06, 5.04), (62.06, 30.44))]

# -------------------------------------------------------------------- battery
PACK = (56.5, 70.0, 19.0)         # Adafruit 353, 6600 mAh, 155 g: the maker's largest (PKCELL drawing). Adafruit lists 54 x 69 x 18
PACK_Y, PACK_Z = 14.8, FLOOR + 0.4        # a thin foam pad under it
SPARE = (13.5, 18.0, 14.0)        # free space beside the cue boards for the harness plugs and fuse
SPARE_AT = (20.25, -41.0, 5.0)
STOPS = [(sx * 29.5, y, 2.0, 10.0) for sx, y in product((-1, 1), (-5, 26))] + \
        [(x, y, 8.0, 2.0) for x, y in ((-12, -21.4), (9.5, -21.4), (-14, 51.0), (14, 51.0))]     # x, y, size

# ------------------------------------------ sensor end of the tracker pod
# Three boards and the card stand on printed posts, at the same place on all five collars. Board corners below are pod X, Y.
SCREW_D, PILOT = 2.0, 1.7         # M2 thread-forming screw for plastic, and the hole it cuts its own thread in
PILOT_Z = 1.0                     # floor left under each pilot hole: the holes are blind, so the seal is not broken
QT = (5.3, 7.4, 3.1)              # a Qwiic plug past a board's edge with its wires turned: out, wide, high (carrier SPEC.md section 8)
SHT_AT, SHT_Z = (2.2, 34.24), 5.6                 # Adafruit 4885, over the vent
SOLAR_AT, SOLAR_Z = (2.2, 31.7), 12.2             # Adafruit 5832 for the solar current, on 5 mm spacers over the SHT40
PACK_INA_AT, PACK_INA_Z = (-21.75, 25.7), 3.7     # Adafruit 5832 for the battery current, turned a quarter turn
CARD_AT, CARD_Z = (1.7, 8.9), 20.7                # Adafruit 4682, over the harness plug. The card comes out toward +Y, above the solar board
# x, y, size x, size y, top, pilot hole or not
MODULE_POSTS = [
    *[(SHT_AT[0] + x, SHT_AT[1] + 15.24, 5.0, 5.0, SHT_Z, True) for x in (2.54, 22.86)],
    *[(SHT_AT[0] + x, SHT_AT[1] + 2.54, 4.6, 4.6, SHT_Z, False) for x in (2.54, 22.86)],
    *[(SOLAR_AT[0] + x, 30.4, 5.0, 7.2, SOLAR_Z, False) for x in (2.54, 22.86)],                # step under the solar board's front edge
    *[(CARD_AT[0] + x, CARD_AT[1] + 20.32, 5.0, 4.5, CARD_Z, True) for x in (2.54, 22.86)],
    (0.9, 19.0, 4.3, 4.0, CARD_Z, False),                                                      # third leg of the card board
    *[(PACK_INA_AT[0] + 17.78, PACK_INA_AT[1] + y, 5.0, 5.0, PACK_INA_Z, True) for y in (2.54, 22.86)],
    *[(PACK_INA_AT[0] + 2.2, PACK_INA_AT[1] + y, 4.0, 4.6, PACK_INA_Z, False) for y in (2.9, 22.5)]]

# ------------------------------------------ guard posts of the battery pod
GUARD = (36.0, 24.0, 8.2)         # room for the charge guard. No circuit exists: ASSUMED
GUARD_AT, GUARD_Z = (-6.6, 43.0), 13.4            # above the cue place, so that a collar can carry both
GUARD_POSTS = [(-6.6 + sx * 15.9, 43.0 + (9.7 if sy > 0 else -7.6), 4.8, 4.8, GUARD_Z, True) for sx, sy in product((-1, 1), repeat=2)]

# ------------------ cue place, in the battery pod only. Y times SIDE. Used by Swift; the other four leave it empty
CUE_POD = "battery"
SKIN = 0.6                        # the sound holes are printed blind, closed on the outside by this. Swift drills them through
BUZZER, CAN = (-7.0, 43.1), (-7.0, 40.56)       # SparkFun BOB-24474, face down, its pin edge outward; the middle of its 9 mm round buzzer
SNOUT = (5.2, 6.0)                # the buzzer sounds out of the side of a snout this wide, this far from its middle, toward the middle of the pod (CUI CBT-09427)
PORT = (-7.0, 38.0)               # floor holes and their membrane, under the snout's mouth
CUP, CUP_WALL, CUP_H = 6.2, 1.4, 1.0            # printed wall round buzzer and mouth: radius round CAN and PORT; a 3 mm foam ring on it closes the gap to the board
SOUND = (1.8, 2.6)                # seven holes: diameter, circle. Inside the 8 mm clear middle of a 12 mm ePTFE sticker
BUZZER_Z = FLOOR + 3.6
HAPTIC_Z = BUZZER_Z + 1.6 + 1.0                   # DRV2605L board taped to the buzzer's back with 1 mm foam tape
PLUG = (7.0, 7.0, 3.1)            # a Qwiic plug past the board's edge with its wires turning: out, wide, high
MOTOR = (21.4, 25.6)              # 10 x 2.9 coin motor bonded to the floor by a clamp pocket
VENT = {"tracker": (15.0, 43.4), "battery": (25.6, 42.0)}               # the same 12 mm sticker inside, over four small holes. Nothing stands out toward the hide
# The leads cross the wall in a TPU boot that sits in a notch in the base's rim. The O-ring crosses its top.
# The boot opens underneath: press it onto the finished cable, then push it down into the notch. The slit is printed only in
# the tail and the sleeve. Between them it is cut with a blade, so that its faces meet: a printed gap there would leak.
NOTCH_Z = 1.0                     # bottom of the notch
NOTCH = (4.3, 5.1)                # half width at the bottom and at the joint. The same both ways, so one boot fits both pods
SQUEEZE = 0.15                    # boot is this much bigger than the notch all round, and stands this proud of the joint
FLANGE_X, FLANGE_T, FLANGE_W, FLANGE_UP = -RING, 2.2, 2.4, 2.5    # inside face it hooks behind, from the pod's upper edge; thickness; overhang; height above the joint, behind the shell's rim
SLEEVE = 7.0                      # inner sleeve that a cable tie squeezes onto mastic tape round the cable
SLEEVE_ROOM, SLEEVE_WALL = 1.6, 1.4               # room for one turn of 1.65 mm tape, wall
TIE = (3.0, 0.7)                  # groove for a 2.5 mm cable tie

# ------------------------------------------- the nose that holds the GNSS patch
NOSE_A, NOSE_Y = 50.0, 0.0        # slope of the slot from the pod's floor, and its middle: clear of the cable boot at Y 19
NOSE_AT = (-31.8, 22.9)           # X, Z of the patch's inner back corner
SLOT_FIT, SLOT_AIR = 0.3, 0.6     # round the patch, 0.4 in all across its thickness; clear gap on its face
SLOT_WALL, SLOT_ROOF = 1.4, 1.6   # sides and back, and over the patch
NOSE_R = 2.5                      # outside edges of the nose
NOSE_TIP = 0.0                    # the outer tip is cut back at 45 degrees by this much
NOSE_FLARE, FLARE_LOW = 0.0, 12.6 # radius where the nose meets the pod's wall, down to this Z: the cable boot is lower
NOSE_NIB = ()                     # small catches on the nose's sides for the soft cap: slot frame X, height over the slot's floor, how proud
NOSE_WEB = ()                     # solid web behind the nose, outside the base: its lowest Z at the wall, and at the nose's back
ROOF_FILL = ()                    # roof thickness where nothing is in the way: general, and in a band along the edge; the band's width
FILL_ROOM = (0.8, 1.0)            # that filling stays this far over the parts, and beside them
NOSE_LOW = -1.0                   # its lowest point. The strap and neoprene drop away from the pod here
SLOT_MOUTH = 2.5                  # past the patch's lower edge, filled with rubber tape and silicone
LEAD_WAY = (-33.0, -29.5, 20.5, 24.8)             # pod X and Z of the pocket ahead of the patch's upper edge, where its lead leaves: it bends 50 degrees and is inside
LEAD_SLOT = (5.0, 1.2, 1.2)       # groove behind the patch that its U.FL plug goes through: width, depth, wall behind it

loadout.tune(globals())
GUARD_POSTS = [(*q[:4], GUARD_Z, q[5]) for q in GUARD_POSTS]    # posts follow the guard
# a collar folder may override any number above
CLEAR = 0.8                       # tallest content to the roof, or more
NOSE_SKIN = 1.2                   # plastic over the highest corner of the patch's slot. The nose ends level with the roof, on the plate


def slot_top():
    """Highest point of the patch's slot: the corner of the patch's own space, or of the air over its face."""
    a, t = math.radians(NOSE_A), PATCH[2] + .4
    return NOSE_AT[1] + max(SLOT_FIT * math.sin(a) + t * math.cos(a), -math.sin(a) + (t + SLOT_AIR) * math.cos(a))


ROOF_Z = {"tracker": max(DECK + CARRIER[2] + MODULES + CLEAR, SEAL_Z + math.ceil((slot_top() + NOSE_SKIN - SEAL_Z) / .2 - 1e-6) * .2 - ROOF),      # whole layers
          "battery": max(PACK_Z + PACK[2] + CLEAR, SEAL_Z + COL_T + .8 + EXTRA)}
TOP = {p: z + ROOF for p, z in ROOF_Z.items()}
HEIGHT = {p: z + BOND + PANEL[2] for p, z in TOP.items()}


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


def lead(room=0.0):
    """Section of the cable with room round it."""
    return dot(0, 0, CABLE / 2 + room)


def notch(over=0.0):
    """Y, Z section of the notch in the base's rim, or of the boot that is `over` bigger."""
    (a, b), top = NOTCH, SEAL_Z + over
    return CS([[(-a - over, NOTCH_Z - over), (a + over, NOTCH_Z - over), (b + over, top), (-b - over, top)]])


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
    s = box(x + way * (out - half) / 2, y + STRAP_Y[p], FLOOR - .5, out + half, 2 * half, POST - FLOOR + .5 + room)
    if p == "tracker" and POST > DECK - .1:                       # its top steps back beside the carrier board
        s -= box(CARRIER_AT[0] - .2 + 20, y + STRAP_Y[p], DECK - .05, 40, 30, 9) ^ box(-20, y + STRAP_Y[p], 0, 40, 30, 30)
    return s


def cup(p, over=0.0):
    """Round the buzzer and the mouth of its snout."""
    return add(dot(*at(p, q), CUP + over) for q in (CAN, PORT)).hull()


def post(p, x, y, l, w, top):
    """Square post with its corners broken, from the floor."""
    x, y = at(p, (x, y))
    return ex(rr(l, w, 0.8).translate((x, y)), FLOOR - .5, top - FLOOR + .5)


def base(p):
    s = chamfer(outline, 0, SEAL_Z, EDGE) - ex(opening[p], FLOOR, SEAL_Z)
    own = MODULE_POSTS if p == "tracker" else GUARD_POSTS
    z = FLOOR - 0.5                                               # posts root into the floor
    bx, by = at(p, BUZZER)
    px, py = at(p, PORT)
    posts = [clamp_post(p, x, y) for x, y in CLAMP]
    if p == CUE_POD:
        posts += [pin(bx + sx * 10.16, by + sy * 10.16, z, d, h - z) for sx, sy in product((-1, 1), repeat=2)
                  for d, h in ((5.4, BUZZER_Z), (2.9, BUZZER_Z + 1.5))]                    # buzzer on pins, a drop of super glue each
        posts += [ex(cup(p, CUP_WALL) - cup(p), z, FLOOR + CUP_H - z)]
    posts += [post(p, *q[:5]) for q in own]
    if p == "tracker":
        posts += [pin(x, y, z, 10.0, DECK - z) for x, y in CARRIER_HOLES]
    else:
        posts += [box(x, y, z, l, w, 12 - z) for x, y, l, w in STOPS]
        posts += [box(sx * 31, y, z, 5, 2, SEAL_Z - z) for sx, y in product((-1, 1), (-5, 26))]    # ties to the ring
    s += add(posts) ^ ex(grow(outline, -2), 0, 30)
    for x, y in CLAMP:
        s -= pin(x, y + STRAP_Y[p], -1, CLEAR_D, POCKET + 1)
        s -= nut_pocket(x, y + STRAP_Y[p], CLAMP_NUT, np.sign(x), 9) + bridge_steps(x, y + STRAP_Y[p], CLAMP_NUT + NUT_T, 1)
    for x, y in LID_SCREWS[p]:
        s -= pin(x, y, -1, CLEAR_D, SEAL_Z + 9)
    if p == "tracker":
        for x, y in CARRIER_HOLES:
            s -= pin(x, y, 1.2, CLEAR_D, 9) + nut_pocket(x, y, CARRIER_NUT, -np.sign(x), 9) + bridge_steps(x, y, CARRIER_NUT + NUT_T, 1)
    s -= add(pin(*at(p, q[:2]), max(PILOT_Z, q[4] - 9), PILOT, 40) for q in own if q[5])
    for k in range(7 if p == CUE_POD else 0):                     # sound leaves under the pod, out of the rain
        a = k * np.pi / 3
        s -= pin(px + (k > 0) * SOUND[1] * np.cos(a), py + (k > 0) * SOUND[1] * np.sin(a), SKIN, SOUND[0], 4)
    vx, vy = at(p, VENT[p])
    s -= add(pin(vx + 2 * sx, vy + 2 * sy, -1, 2.0, 5) for sx, sy in product((-1, 1), repeat=2))
    return loadout.reshape(p.title() + "Base", s - wall_notch(p))


def wall_notch(p, over=0.0, x0=-POD_X / 2 - 1, inside=0.5):
    """The notch through the whole seal ring, which is wider where it goes round a lid screw."""
    x1 = 14 - POD_X / 2
    return notch(over).extrude(x1 - x0).rotate((90, 0, 90)).translate((x0, EXIT[p], 0)) - ex(grow(opening[p], -inside), -1, 40)


def boot():
    """Split TPU boot, drawn in place in the tracker pod. Neck in the notch, flange behind the wall, tail outside, sleeve inside.
    Its two sides are made the same, so it also fits the battery pod, whose rim is the mirror image."""
    p = "tracker"
    edge = -POD_X / 2
    inner = edge + RING
    s = wall_notch(p, SQUEEZE, edge + 0.05, 0.05)
    fl = notch(FLANGE_W) ^ CS.square((60, SEAL_Z + FLANGE_UP - FLOOR)).translate((-30, FLOOR + .05))
    s += fl.extrude(FLANGE_T).rotate((90, 0, 90)).translate((inner + 0.1, EXIT[p], 0)) ^ ex(grow(opening[p], -.05), 0, 40)
    end = inner + 0.1 + FLANGE_T
    skin = lead(SLEEVE_ROOM + SLEEVE_WALL)
    s += swept(p, skin, inner + 1, end + SLEEVE) ^ box(0, 0, FLOOR + .05, 200, 200, 60)
    s += swept(p, lead(LEAD_GAP + 1.3), edge - TAIL, inner)
    s -= add(clamp_post(p, x, y, .15) for x, y in CLAMP) - wall_notch(p)
    s -= swept(p, lead(), edge - TAIL - 5, edge - .3) + swept(p, lead(-.1), edge - .31, end + .01)       # snug on the jacket through the wall
    s -= swept(p, lead(SLEEVE_ROOM), end, end + SLEEVE + 5)
    s -= add(swept(p, lead(SLEEVE_ROOM - k * .2), end - k * .2, end) for k in range(1, 9))       # a cone, so it prints standing
    s -= swept(p, lead(SLEEVE_ROOM + SLEEVE_WALL + 2) - lead(SLEEVE_ROOM + SLEEVE_WALL - TIE[1]), end + 2.5, end + 2.5 + TIE[0])
    slit = CS.square((0.6, 20)).translate((-0.3, -20))
    s -= swept(p, slit, edge - TAIL - 5, edge - .3) + swept(p, slit, end, end + SLEEVE + 5)      # the wall's part is cut by hand
    s = s ^ box(edge - TAIL + 50, EXIT[p], -20, 100, 60, 60)
    return s ^ s.mirror((0, 1, 0)).translate((0, 2 * EXIT[p], 0))


def nosed(s):
    """Slot frame to pod frame. In the slot frame the patch lies flat with its inner back edge on X = Z = 0, and it leaves toward -X."""
    return s.rotate((0, -NOSE_A, 0)).translate((NOSE_AT[0], NOSE_Y, NOSE_AT[1]))


def slot(mouth=30.0, lead=True):
    """The patch's space, open at its lower end, with the lead's groove behind it and near the top a hole and a pocket into the pod.
    The hole passes the U.FL plug; the lead itself comes off the middle of the patch's upper edge (parts photo)."""
    l, w, t = PATCH[0] + mouth, PATCH[1] + 2 * SLOT_FIT, PATCH[2] + .4
    s = box((SLOT_FIT - l) / 2, 0, 0, l + SLOT_FIT, w, t) + box(-1 - l / 2, 0, 0, l, PATCH[1] - 2, t + SLOT_AIR)
    if lead:
        s += box(-2 - l / 2, 0, -LEAD_SLOT[1], l, LEAD_SLOT[0], LEAD_SLOT[1] + .1) + box(-5, 0, -6, 5, LEAD_SLOT[0], 6.1)
    x0, x1, z0, z1 = LEAD_WAY
    return nosed(s) + box((x0 + x1) / 2, 0, z0, x1 - x0, LEAD_SLOT[0], z1 - z0) if lead else nosed(s)


def nose():
    """Solid round the slot. It grows from the rim's print face at 40 degrees from upright, so nothing holds it up."""
    w, t = PATCH[1] / 2 + SLOT_FIT, PATCH[2] + .4 + SLOT_AIR + SLOT_ROOF
    skin = add([dot(sy * w, 0, SLOT_WALL) for sy in (-1, 1)] + [dot(sy * (w + SLOT_WALL - NOSE_R), t - NOSE_R, NOSE_R) for sy in (-1, 1)]).hull()
    skin += CS.square((LEAD_SLOT[0] + 2.8, LEAD_SLOT[1] + LEAD_SLOT[2] + 1), True).translate((0, .5 - (LEAD_SLOT[1] + LEAD_SLOT[2]) / 2))
    x0 = -PATCH[0] - SLOT_MOUTH
    solid = skin.extrude(30 - x0).rotate((90, 0, 90)).translate((x0, 0, 0))
    if NOSE_TIP:
        q = NOSE_TIP
        solid -= CS([[(x0 - 1, t - q - 1), (x0 + q + 1, t + 1), (x0 - 1, t + 1)]]).extrude(99).rotate((90, 0, 0)).translate((0, 49, 0))
    if NOSE_NIB:
        nx, nz, up = NOSE_NIB
        for sy in (-1, 1):
            f = w + SLOT_WALL
            solid += M.hull_points(np.array([[nx + a, sy * (f - .3), nz + b] for a in (-3.2, 2.6) for b in (-2.5, 2.5)] + [[nx + a, sy * (f + up), nz + b] for a in (.6, 2.0) for b in (-1.8, 1.8)]))
    s = nosed(solid)
    s = s ^ box(NOSE_AT[0] + 1.5 - 50, 0, NOSE_LOW, 100, 99, TOP["tracker"] - NOSE_LOW)
    wall, y = -POD_X / 2 - .5, 2 * (w + SLOT_WALL)
    if NOSE_WEB:                                                  # fills the notch between the nose's back and the base's side
        a = math.radians(NOSE_A); back = lambda z: NOSE_AT[0] - (NOSE_AT[1] - z) / math.tan(a) - .8
        z0, z1 = NOSE_WEB
        web = CS([[(wall, z0), (wall, SEAL_Z + .6), (wall + 1.5, SEAL_Z + .6), (wall + 1.5, SEAL_Z + 4), (back(SEAL_Z + 4), SEAL_Z + 4), (back(z1), z1)]])
        web = max((web, CS([[*map(tuple, web.to_polygons()[0][::-1])]])), key=lambda q: q.area()) if web.is_empty() else web
        s += web.extrude(y - 2).rotate((90, 0, 0)).translate((0, NOSE_Y + y / 2 - 1, 0))
    if NOSE_FLARE:                                                # big inside radii where it leaves the wall, layer by layer
        top, near = TOP["tracker"], CS.square((40, y + 2 * NOSE_FLARE + 2), True).translate((-50, NOSE_Y))
        fresh = M()
        for a, b in steps(FLARE_LOW, top, .2):
            q = outline if b <= top - CHAMFER else section(b - (top - CHAMFER))
            mine = s.slice((a + b) / 2)
            round_ = grow(grow(q + mine, NOSE_FLARE), -NOSE_FLARE)
            extra = grow(grow(round_ - q - mine, -.1), 1.1) ^ round_ ^ CS.square((60, 90), True).translate((-POD_X / 2 - 30 + 1.2, NOSE_Y))
            fresh += ex(extra ^ near, a, b - a + 1e-3)
        s += fresh ^ box(0, 0, -20, 300, 300, 20 + top)
    return s


def shell(p, nosy=True):
    """Rim and screw columns grow in from the wall at 45 degrees, so nothing needs support roof down."""
    roof, top, rim, col = ROOF_Z[p], TOP[p], SEAL_Z + RIM_T, SEAL_Z + COL_T + 1.2
    WALL = SHELL_WALL[p]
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
    hollow = add(cavity)
    if ROOF_FILL:
        hollow -= roof_fill(p, hollow)
    s -= hollow + ex(groove[p], SEAL_Z - 1, GROOVE_D + 1)
    s -= ex(rr(*PADS[:2], 1).translate((0, PADS[2] * SIDE[p])), roof - 1, 9)
    s -= ex(marks(), top - MARK[2], 9)
    for x, y in LID_SCREWS[p]:
        s -= pin(x, y, SEAL_Z - 1, CLEAR_D, COL_T + 1) + lid_nut(x, y)
    if p == "tracker" and SMA_Z + 4.6 + .6 > roof and (not ROOF_FILL or "SMA adapter" in contents(p)):        # only if the roof is low, and only for the collar that carries the plug
        s -= box(SMA_AT[0], SMA_AT[1] - 1 + SMA_ROOM[1] / 2, roof - 1, SMA_ROOM[0], SMA_ROOM[1], 1 + SMA_ROOM[2])
    if p == "tracker" and nosy:                                   # rounded: the nose meets the wall in points too close for an STL to keep apart
        s = (s + nose() - slot()).warp_batch(lambda q: np.round(q, 3))
    return loadout.reshape(p.title() + "Shell", s)


def roof_fill(p, hollow):
    """Extra roof wherever nothing is under it. It only ever steps back on the way down, so it prints roof down without support."""
    sys.modules.setdefault("pods", sys.modules[__name__])
    if not hasattr(sys.modules.get("parts"), "ROWS"):
        sys.modules.pop("parts", None)                            # it may be half read: it and this module need each other's numbers
    import parts
    most, edge, band = ROOF_FILL
    top, lid = TOP[p], PADS
    under = []
    for r in loadout.rows(parts.ROWS):
        if r.pod == p and not r.name.startswith(("panel", "GNSS patch")):
            under.append((r.solid(), .4 if r.name in ("GNSS lead", "LTE antenna") else FILL_ROOM[0]))
    under += [(ex(rr(lid[0] + 1, lid[1] + 1, 1.5).translate((0, lid[2] * SIDE[p])), 0, ROOF_Z[p]), 9)]       # the wire slot stays open
    if p == "tracker":
        under += [(box(-27.0, NOSE_Y, 0, 14.0, 9.0, 24.4), .3)]       # the patch's lead comes in here
    out, now = [], None
    for a, b in reversed(steps(top - edge, ROOF_Z[p], .2)):
        free = grow(hollow.slice((a + b) / 2), .6)
        busy = [x.trim_by_plane((0, 0, 1), a - k).project() for x, k in under if x.bounding_box()[5] > a - k]
        q = free - grow(add(busy), FILL_ROOM[1]) if busy else free
        if a < top - most - 1e-6:
            q -= grow(outline, -SHELL_WALL[p] - band)
        q = grow(grow(q, -.8), .8)                                # no slivers
        now = q if now is None else q ^ now
        out.append(ex(now, a, b - a + 1e-3))
    return add(out)


def marks():
    """Four corner marks round the panel, seen from above. The panel goes just inside them."""
    gap, w, _, arm = MARK
    x, y = PANEL[0] / 2 + gap, PANEL[1] / 2 + gap
    ring = rr(2 * x + 2 * w, 2 * y + 2 * w, 2.5) - rr(2 * x, 2 * y, 2.5 - w)
    return ring ^ add(CS.square((arm, arm), True).translate((sx * (x + w - arm / 2), sy * (y + w - arm / 2))) for sx, sy in product((-1, 1), repeat=2))


def gasket(z=0.0):
    a, b, c, d = GASKET
    return ex(rr(a, b, 1.5) - rr(c, d, 1.5), z, BOND)


def stand(s):
    """A boot turned so that its cable hole is upright and it stands on the sleeve."""
    return s.rotate((0, CABLE_EDGE_A, 0)).rotate((0, 90, 0))


def coupons():
    """The hardest seal corner of the tracker pod, same tuple as PARTS: two lid screws, a pod clamp's nut, the O-ring's bends and the notch for the cable boot."""
    def corner(top):
        return box(20 - POD_X / 2, POD_Y / 2 - 26.5, 0, 40, 53, top)

    return {"SealCornerBase": (PARTS["TrackerBase"][0] ^ corner(SEAL_Z), 1, False),
            "SealCornerShell": (shell("tracker", False) ^ corner(18.1), 1, True),
            "NoseSlot": (PARTS["TrackerShell"][0] ^ box(-54, NOSE_Y, -1, 50, 36, 60), 1, True)}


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
    WALL = SHELL_WALL["tracker"]
    y, z = WALL + .1 - POD_Y / 2, SEAL_Z + RIM_T + RING - WALL + .3       # where the slope meets the wall
    top = TOP["tracker"] - CHAMFER - .9 - (WALL - 2) * .42                             # the wall turns in above this
    d, t = (LTE[2] - (top - z)) / 2 ** .5, LTE[1]
    q = [(y, top), (y, z + .1), (y + d, z + .1 - d), (y + d + t * .7, z + .1 - d + t * .7), (y + t, z + .1 + t * .41), (y + t, top)]
    return CS([q]).extrude(LTE[0]).rotate((90, 0, 90)).translate((-LTE[0] / 2, 0, 0))


def can(p):
    """The buzzer on its board: 9 mm round, 2.5 +0.2 high, and its snout."""
    x, y = at(p, CAN)
    return pin(x, y, BUZZER_Z - 2.7, 9, 2.8) + box(x, y - SIDE[p] * SNOUT[1] / 2, BUZZER_Z - 2.7, SNOUT[0], SNOUT[1], 2.8)


def sma():
    """The GNSS breakout's edge jack and the plug on it, along +Y. The jack's flange is 7.93 round and its middle 0.65 above the
    breakout's top (Linx CONSMA003.062, which matches SparkFun's footprint). The plug's nut is 7.92 across flats, 9.15 across corners
    (Pasternack PE4589, 26.9 long); 33 past the edge is a plug that does not overlap the jack at all."""
    x, y, z = *SMA_AT, SMA_Z
    rod = lambda r, a, b: M.cylinder(b - a, r, r, 48).rotate((-90, 0, 0)).translate((x, y + a, z))
    return rod(3.97, 0, 2) + rod(4.6, 2, 13) + rod(3.6, 13, 33)


def pack():
    """Three round cells side by side in a sleeve."""
    r = PACK[2] / 2
    return add(M.cylinder(PACK[1], r, r, 64).rotate((90, 0, 0)).translate((sx * (PACK[0] / 2 - r), PACK_Y + PACK[1] / 2, PACK_Z + r)) for sx in (-1, 1)).hull()


def board(x0, y0, x1, y1, z0, z1):
    """Block over a rectangle in carrier coordinates."""
    a, b = on_carrier(x0, y0), on_carrier(x1, y1)
    return box((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z0, b[0] - a[0], b[1] - a[1], z1 - z0)


def contents(p, kinds=("part", "room")):
    """Everything this collar carries in pod p, from the table in parts.py."""
    return {r.name: r.solid() for r in table(p) if r.kind in kinds}


def table(p):
    import parts                                                  # it needs this module's numbers
    return [r for r in loadout.rows(parts.ROWS) if r.pod == p]


# name: (shape in its pod's frame, printed per collar, flip onto its print face).
PARTS = {
    "TrackerBase": (base("tracker"), 1, False),
    "TrackerShell": (shell("tracker"), 1, True),
    "BatteryBase": (base("battery"), 1, False),
    "BatteryShell": (shell("battery"), 1, True),
    "Boot": (loadout.reshape("Boot", boot()), 2, stand),
}
TPU = {"Boot"}
SHELLS = {p: {**{k: PARTS[k][0] for k in (p.title() + "Base", p.title() + "Shell")},
              "gasket": gasket(TOP[p]), "Boot" + p.title(): PARTS["Boot"][0].translate((0, EXIT[p] - EXIT["tracker"], 0))} for p in PODS}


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
        rows = table(p)
        things, lids, edge = {r.name: r.solid() for r in rows}, LID_SCREWS[p], outline - grow(outline, -LAND + .02)
        cord = "cable " + ("A" if p == "tracker" else "B")
        for t in (3.0, 4.0):
            s = {**SHELLS[p], **things, "oring": oring(p), "lid screws": lid_screws(p), "clamp screws": clamp_screws(p, t),
                 "strap": box(0, STRAP_Y[p], -t, POD_X, STRAP_W, t)}
            soft = "Boot" + p.title()                             # squeezed on purpose by the notch and the O-ring
            bad = [(n, k, v) for (n, a), (k, c) in combinations(s.items(), 2) if (v := overlap(a, c)) > 1e-3 and soft not in (n, k)]
            bad += [(soft, k, v) for k, c in s.items() if k != soft and (v := overlap(s[soft], c)) > (90 if k.endswith(("Base", "Shell")) else 4 if k == "oring" else 20 if k == cord else 1e-3)]
            ok(f"{p}: nothing overlaps, {t:.0f} mm strap", not bad, bad or f"{len(s) * (len(s) - 1) // 2} pairs; the boot is squeezed by {overlap(s[soft], b):.0f} mm3")
        for r in rows:                                            # a custom shape must agree with the size its row states
            if r.shape and r.kind == "part":
                q = things[r.name].bounding_box()
                real = sorted(q[i + 3] - q[i] for i in range(3))
                near = max(abs(a - c) for a, c in zip(real, sorted(r.size)))
                if near > 1.5 and r.name not in ("GNSS patch", "LTE antenna", "SIM card"):              # those three lie at a slope or in a socket
                    ok(f"{p}: {r.name} is drawn at the size its row gives", False, f"{np.round(real, 1)} against {r.size}")
        out = {r.name: things[r.name] for r in rows if r.ride == "base"}
        bad = [(k, v) for k, x in out.items() if (v := overlap(lift(x, 30), b)) > 1e-3]
        ok(f"{p}: every part lifts straight out of the base", not bad, bad or ", ".join(out))
        inside = {r.name: things[r.name] for r in rows if r.ride != "shell"}
        bad = hits(lift(sh, 30, 75), inside)
        ok(f"{p}: shell lowers straight over every part", not bad, bad or "")
        order = sorted((r for r in rows if r.step), key=lambda r: r.step)
        bad = [(r.name, q.name) for r in order for q in order if q.step < r.step and overlap(lift(things[r.name], 30), things[q.name]) > 1e-3]
        ok(f"{p}: every part goes in from above past the parts already there", not bad, bad or ", ".join(r.name for r in order))
        room = ex(opening[p], SEAL_Z, 40)
        tight = min((round(x.trim_by_plane((0, 0, 1), SEAL_Z).min_gap(ex(outline, SEAL_Z, 40) - room, 5), 2), k) for k, x in out.items()
                    if x.bounding_box()[5] > SEAL_Z)
        ok(f"{p}: parts keep 0.2 from the shell's rim going past", tight[0] >= .2, f"{tight[1]} {tight[0]} mm")
        high = max((x.bounding_box()[5], k) for k, x in out.items() if k != "SMA adapter")          # that one has its own recess, checked below
        ok(f"{p}: tallest part clears the roof by 0.8", ROOF_Z[p] - high[0] >= .79, f"{high[1]} {ROOF_Z[p] - high[0]:.2f} mm")

        g, bores = groove[p], add(dot(x, y, CLEAR_D / 2) for x, y in lids)
        stretch, dash = ring_choice(p)
        ok(f"{p}: seal is one closed ring", len(g.decompose()) == 1 and g.num_contour() == 2 and opening[p].num_contour() == 1, f"{ring_length(p):.0f} mm round")
        ok(f"{p}: a stock O-ring fits", 0 <= stretch <= .04, f"AS568 {dash}, stretched {stretch:.1%}, squeezed {1 - GROOVE_D / ORING:.0%}")
        fill = math.pi * ORING ** 2 / 4 / (GROOVE_W * GROOVE_D)
        ok(f"{p}: O-ring groove is 65 to 90% full", .65 <= fill <= .9, f"{fill:.0%}")
        ok(f"{p}: seal lands", (g ^ edge).area() < 1e-3 and apart(g, opening[p], LAND - .02), f"{LAND} outside and inside, groove {GROOVE_W} x {GROOVE_D}")
        bt = SHELLS[p]["Boot" + p.title()]
        face = b.slice(SEAL_Z - .05) + bt.slice(SEAL_Z - .05) + bores
        open_ = (grow(g, LAND - .1) - face).area()
        ok(f"{p}: base and boot give the O-ring and both lands a solid face", open_ < .5, f"{open_:.2f} mm2 open")
        # What stays open round the leads, seen along X at places through the wall. The hand cut is taken as closed.
        solids = [b, sh, bt, things[cord]]
        gate = wall_notch(p, 0, -POD_X / 2 - 1, 0.0)
        paths = [(gate ^ box(x, EXIT[p], 0, .02, 40, SEAL_Z - .01) - add(solids)).volume() / .02 for x in np.arange(1.0, RING - .3, .6) - POD_X / 2]
        ok(f"{p}: boot and cable fill the notch", min(paths) < .15, f"{min(paths):.2f} mm2 open at the tightest place, {max(paths):.2f} at the loosest")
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
        pull = sum(overlap(bt.translate((-1.5, 0, 0)), q) - overlap(bt, q) for q in (b, sh))          # beyond what the notch squeezes anyway
        push = overlap(bt.translate((0, 0, 1)), sh) - overlap(bt, sh)
        ok(f"{p}: boot cannot be pulled out or lifted", pull > 10 and push > 5, f"{pull:.0f} and {push:.0f} mm3 in the way")
        ok(f"{p}: boot drops into its notch from above", max(overlap(lift(bt, h), b) for h in (1, 2, 4, 6)) < overlap(bt, b) + 5, "rubs no more than it is squeezed")
        # Hide under the pod with the strap squeezed to 3 mm, from x toward the ridge.
        near = {}
        for k, s, reach in (("cable boot", SHELLS[p]["Boot" + p.title()], -POD_X / 2), ("lid screws", lid_screws(p), POD_X / 2 - COL_R - 3)):
            hide = min(bal.Neck(g).gap(POD_AT, reach) for g in bal.NECKS.values()) + 3 + RIDE
            near[k] = hide + s.bounding_box()[2]
        ok(f"{p}: nothing under the pod touches the hide", near["cable boot"] >= 2 and min(near.values()) >= 1, ", ".join(f"{k} {v:.1f}" for k, v in near.items()) + " mm away")
        flat = grow(outline, -EDGE)
        ok(f"{p}: lid screw heads sit on the flat underside", (add(dot(x, y, 2.85) for x, y in lids) - flat).area() < 1e-3)
        # The solar panel on its gasket.
        panel, glue = things["panel " + ("A" if p == "tracker" else "B")], CS.square(GASKET[:2], True) - rr(*GASKET[2:], 1.5)
        face, wires = sh.slice(TOP[p] - .1), rr(*PADS[:2], 1).translate((0, PADS[2] * SIDE[p]))
        ok(f"{p}: the roof is one flat face but for the wire slot and the marks", sh.bounding_box()[5] == TOP[p] and (section(CHAMFER) - wires - marks() - grow(face, .2)).area() < .1, f"{face.area() / 100:.0f} cm2 on the plate, Z {TOP[p]:.1f}")
        off = [(d * math.cos(a), d * math.sin(a)) for d in (0, 1, 2) for a in np.arange(0, 6.28, math.pi / 8)]
        big = CS.square([v + .2 for v in GASKET[:2]], True)
        ok(f"{p}: gasket has flat plastic under it 2 mm out of place", all((big.translate(d) - section(CHAMFER)).area() < 1e-3 for d in off))
        ok(f"{p}: gasket leaves the wire slot open 2 mm out of place", all(((glue.translate(d) ^ wires).area()) < 1e-3 for d in off))
        leak = [k for k in np.arange(12, 5, -.1) if all((grow(wires + rr(*GASKET[2:], 1.5).translate(d), k) - CS.square(GASKET[:2], True).translate(d)).area() < 1e-3 for d in off)]
        ok(f"{p}: gasket seals 10 mm wide or more round window and slot", leak and leak[0] >= 10, f"{leak[0] if leak else 0:.1f} mm")
        ok(f"{p}: the marks are clear of the roof's edge and seen round the panel", (marks() - grow(section(CHAMFER), -.8)).area() < 1e-3 and (marks() ^ CS.square(PANEL[:2], True)).area() < .5,
           f"{(MARK[0])} mm from the panel's edge, {MARK[1]} wide, {MARK[2]} deep")
        ok(f"{p}: the largest panel stays on the flat face 1 mm out of place", all((rr(PANEL[0] + PANEL_TOL, PANEL[1] + PANEL_TOL, .01).translate(d) - section(CHAMFER)).area() < 1e-3 for d in off[:32]))

    if "SMA adapter" in contents("tracker"):
        gap = contents("tracker")["SMA adapter"].min_gap(PARTS["TrackerShell"][0], 5)
        ok("tracker: the GNSS plug's nut clears its recess in the roof", gap >= .6, f"{gap:.2f} mm")
    # The cue place is printed on every collar, so it is checked on every collar.
    p, b, x, y = CUE_POD, PARTS[CUE_POD.title() + "Base"][0], *at(CUE_POD, CAN)
    ring = ex(cup(p, CUP_WALL) - cup(p), FLOOR + CUP_H + .01, BUZZER_Z - FLOOR - CUP_H - .01)
    mouth = ex(cup(p), FLOOR, 9) ^ box(x, y - SIDE[p] * (SNOUT[1] + 1), 0, SNOUT[0], 2, 20)
    ok(f"{p}: 1.8 mm of open air before the buzzer's side mouth", mouth.bounding_box()[4] - mouth.bounding_box()[1] >= 1.8 and not hits(box(x, y - SIDE[p] * (SNOUT[1] + .9), FLOOR + .4, SNOUT[0], 1.7, 3), {"base": b, "ring": ring}))
    x, y = at(p, PORT)
    skin = (b ^ pin(x, y, -1, 7, 1 + SKIN)).volume() / (math.pi * 3.5 ** 2 * SKIN)
    if loadout.OWN_SHAPE and skin < .97:
        print(f"     {p}: this collar's own base opens the sound holes: {skin:.0%} of the skin is left")
    else:
        ok(f"{p}: sound holes are closed, with {SKIN} of plastic to drill through on Swift", skin > .97 and (b ^ pin(x, y, SKIN + .1, 1.0, FLOOR - SKIN - .2)).is_empty(), f"{skin:.0%} of the skin")
    # Module posts.
    b, sh = PARTS["TrackerBase"][0], PARTS["TrackerShell"][0]
    for name, own in (("tracker", MODULE_POSTS), ("battery", GUARD_POSTS)):
        s = PARTS[name.title() + "Base"][0]
        floor = min((s ^ pin(*at(name, q[:2]), -1, 1.0, max(PILOT_Z, q[4] - 9) + 1)).volume() / (math.pi * .25) for q in own if q[5])
        ok(f"{name}: screw holes for the modules are blind", floor >= .95, f"{floor:.1f} mm of floor under the thinnest")
    grip = {"SHT40 and solar INA228, M2 x 12": (SOLAR_Z + 1.6, 12, SHT_Z), "battery INA228, M2 x 4": (PACK_INA_Z + 1.6, 4, PACK_INA_Z), "microSD, M2 x 6": (CARD_Z + 1.6, 6, CARD_Z), "charge guard, M2 x 6": (GUARD_Z + 1.6, 6, GUARD_Z)}
    bad = {k: (round(top - (head - long), 1), round(head - long - max(PILOT_Z, top - 9), 1)) for k, (head, long, top) in grip.items()}
    ok("module screws bite 2.4 mm or more, 1.2 of their diameter, and do not bottom", all(v[0] >= 2.4 and v[1] >= .3 for v in bad.values()), ", ".join(f"{k} {v[0]} deep, {v[1]} spare" for k, v in bad.items()))
    slot_z = CARD_Z + 1.9
    way = add(box(CARD_AT[0] + 12.7, CARD_AT[1] + 27.1 - 7.5 + d, slot_z + .02, 11.0, 15.0, 1.0) for d in np.arange(0, 15.6, .5))
    bad = hits(way, {**{k: x for k, x in contents("tracker").items() if not k.startswith("microSD")}, "base": b})
    ok("the card pulls out toward the free end with only the lid off", not bad and "microSD board" in contents("tracker"), bad or "15 mm of travel, clear of every part")
    finger = box(CARD_AT[0] + 12.7, CARD_AT[1] + 27.1 + 5, CARD_Z + 1.9, 14, 9.8, ROOF_Z["tracker"] - CARD_Z - 2)
    bad = hits(finger, {**contents("tracker"), "base": b})
    ok("room for two fingers on the card from above", not bad, bad or "14 x 10 mm")
    print("Nose")
    sh, b, things = PARTS["TrackerShell"][0], PARTS["TrackerBase"][0], contents("tracker")
    patch, inside = things["GNSS patch"], {k: v for k, v in things.items() if k not in ("GNSS patch", "panel A")}
    away = lambda d: (-d * math.cos(math.radians(NOSE_A)), 0, -d * math.sin(math.radians(NOSE_A)))
    ok("patch slides in from below", max(overlap(patch.translate(away(d)), sh) for d in range(0, 40, 2)) < 1e-3)
    held = [overlap(patch.translate(d), sh) for d in ((0, 0, 1), (0, 1, 0), (0, -1, 0), (1.2, 0, 0), away(-1))]
    ok("slot stops the patch every way but back out", min(held) > 5, ", ".join(f"{v:.0f}" for v in held) + " mm3 in the way of 1 mm")
    near = slot(0, False).min_gap(box(0, 0, -20, 300, 300, 80) - shell("tracker", False) - nose(), 9)
    ok("walls round the patch", near >= 1.2, f"{near:.2f} mm or more, {SLOT_ROOF} over its face past {SLOT_AIR} of air")
    ok("shell, nose and all, lowers past the base", max(overlap(sh.translate((0, 0, h)), b) for h in range(0, 34, 3)) < 1e-3)
    low = nose()
    drop = (low ^ box(-POD_X / 2 - .15, 0, -5, .3, 60, 60)).bounding_box()[2] - SEAL_Z
    ok("nose stays off the base's rim", drop >= .4, f"{drop:.2f} mm above the joint at the wall")
    ball = nosed(M.sphere(1.25, 24).translate((-5.2, 0, -4.2)))
    bad = hits(ball, {**inside, "shell": sh, "base": b})
    ok("room behind the hole for the patch's lead to turn with the lid on", not bad, bad or "a 2.5 mm ball fits; the U.FL plug goes through before the lid does")
    # 1.4 mm lead straight out of the patch's upper edge, then level into the pod. The breakout's own face there is under Z 22.
    run = nosed(box(.1, 0, .2, 2.0, 1.4, 1.4)) + box(-30.0, 0, 22.9, 3.0, 1.4, 1.4)
    ok("patch's lead runs out of its upper edge into the pod", overlap(run, sh) < 1e-3, f"{overlap(run, sh)} mm3 in the way")
    nb, lb = patch.bounding_box(), things["LTE antenna"].bounding_box()
    far = math.dist([(nb[i] + nb[i + 3]) / 2 for i in range(3)], [(lb[i] + lb[i + 3]) / 2 for i in range(3)])
    ok("patch and LTE antenna are 70 mm or more apart, middle to middle", far >= 70, f"{far:.0f} mm, nearest points {patch.min_gap(things['LTE antenna'], 200):.0f}")
    lb = low.bounding_box()
    print(f"     nose stands {-POD_X / 2 - lb[0]:.1f} mm past the pod, {lb[4] - lb[1]:.1f} wide, Z {lb[2]:.1f} to {lb[5]:.1f}")

    import parts
    print("Free space on the common build")
    for p in PODS:
        for k, q in parts.FREE[p].items() if loadout.FILE is None else ():
            bad = hits(box(*q[:3], *q[3:]), {**contents(p), **SHELLS[p]})
            ok(f"{p}: {k} is empty", not bad and overlap(lift(SHELLS[p][p.title() + "Shell"], 30, 75), box(*q[:3], *q[3:])) < 1e-3, bad or f"{q[3]:.0f} x {q[4]:.0f} x {q[5]:.1f} mm at X {q[0]:.0f}, Y {q[1]:.0f}, from Z {q[2]:.1f}")

    grams = {}
    for name, (s, _, flip) in {**PARTS, **coupons()}.items():
        a = bed(s, flip)
        over, z = unsupported(a)
        grams[name] = a.volume * .00104                           # ASA
        ok(f"{name}: prints without support", over < .2, f"{over:.2f} cm2 of wide bridge or ledge" + (f", worst at z {z:.1f}" if over else ""))
        ok(f"{name}: one clean solid", a.is_volume and a.body_count == 1 and a.area_faces.min() > 0,
           f"{a.extents.round(1)} mm, {a.volume / 1000:.1f} cm3, {grams[name]:.1f} g solid")
    for p in PODS:
        g = sum(grams[k] for k in (p.title() + "Base", p.title() + "Shell", "Boot"))
        ok(f"{p}: printed mass", g <= 112, f"{g:.1f} g solid")
        print(f"     {p} pod {POD_X:.0f} x {POD_Y:.0f} x {HEIGHT[p]:.1f} mm, shell top {TOP[p]:.1f}")
    print("PASS all pod checks" if not failures else "FAILED: " + "; ".join(failures))
    return not failures


if __name__ == "__main__":
    sys.exit(not check())
