"""Everything on the Pannier 12A strap except the two pods. Millimetres.

Saddles and the throat shoe use the pod frame about the strap centre: strap from
Z = -STRAP_T to 0, pod or shoe above it. Nape parts are drawn on a flat strap
whose top face is Z = 0, X along the strap toward the tracker pod, Y along the
spine toward the pods' cable exits, patch centre at X = 0. on_nape() bends them.
No nape is flat, so the pad, keepers and covers are shaped to meet on a curved
strap; on a flat one they overlap by up to 3 mm.

    python -B strapkit.py        checks every part, exits 1 if a limit is broken
"""
from itertools import combinations, product
import sys

import balance as bal
from shape import CLEAR_D, CS, INSERT_D, M, add, bed, box, chamfer, dot, ex, grow, lift, m, np, pin, rr, screw, steps
from spec import (ARCH_POD, ARCH_THROAT, BAR, CABLE, CABLE_EDGE_Z, CLAMP, CLAMP_SCREW, COAX, COAX_AT, EXIT, LEAD_GAP, PATCH, POD_X, RIDE,
                  SEAT, SITE, STEEL, STRAP_T, STRAP_W, STRAP_Y)

PETG_G, TPU_G = 0.00127, 0.00121  # g per mm3 of solid plastic
WALL = 1.2                        # thinnest wall anywhere

# ----------------------------------------------------------------- saddles
EAR = 4.4                         # corner radius round a screw: 33.6 + 4.4 is the pod's edge
WAIST = 27.4                      # half width between the ears: backs all of a 50.8 strap, no more
POCKET_D = 6.2                    # 5.7 head. HEAD_D (6.6) would leave a 1.1 wall at the pod's edge
ROUND = 2.0                       # edge radius toward the animal
SWELL, SWELL_IN, SWELL_OUT = 0.8, 5.0, 13.0   # low swelling that hides a screw head: height, flat radius, foot radius
LEAVE = 1.6                       # chamfer the strap leaves over

# ------------------------------------------------------------------ throat
THROAT_CLAMP = list(product((-30.0, 30.0), (-30.0, 30.0)))    # as close to the bar as the inserts allow
THROAT_RIDE = 2.0                 # the arch is 5 deep at the screws, so the middle can be thinner than RIDE
SHOE_FLOOR, SHOE_WALL, SHOE_EDGE = 1.8, 2.4, 1.6              # skin under the bar, side wall, outer chamfer
SHOE_RIM = 1.2                    # radius on the rim that faces the hide
SHOE_DEPTH = BAR[2] + 0.4
INSERT_HOLE = 5.5                 # the longest screw reaches 4.0
GUTTER_X, GUTTER = 15.0, (3.0, 0.6)     # two drain grooves under the bar: place, width and depth

# -------------------------------------------------------------- cable cover
LANE_Y = 14.0                     # cable line on the strap: as near the pod exit as a 44 strap can be sewn
JOG_Y = EXIT["tracker"] - STRAP_Y["tracker"]                  # cable exit from the strap centre, 39
JOG_R = 40.0                      # bend of the printed side step, 6.5 cable diameters
FLOOR, SKIN = 1.2, 1.25           # cover under and over the cable
BORE_R, COAX_R = CABLE / 2 + LEAD_GAP, COAX / 2 + LEAD_GAP
BORE_Z = FLOOR + BORE_R
COAX_AT = (COAX_AT[0], BORE_Z + COAX_AT[1])       # tucks under the side of the cable
DIP = 26.0                        # length over which the cover drops to meet the groove under the pod
SLIT = 0.8                        # press the cable in through the floor; nothing is threaded
FLANGE_T, FLANGE_Y = 1.4, (4.0, 22.4)   # sewing strip
SEW_Y, SEW_PITCH, SEW_D = (6.0, 20.6), 8.0, 1.6
HUMP_FOOT = (-6.6, 5.6)           # width of the tube at the strap, from the cable
NOSE = 14.0                       # last part has no strip, so it can dip under the pod

# ---------------------------------------------------------------- nape pad
ROOF, AIR, BACK = 1.6, 0.6, 0.8   # over the patch, clear gap on its face, silicone behind it
FIT = 0.3                         # round the patch
PAD_H = BACK + PATCH[2] + AIR + ROOF
CUP = (PATCH[0] / 2 + FIT, PATCH[1] / 2 + FIT)                # half sizes of the patch cavity
PATCH_Y = LANE_Y - BORE_R - WALL - CUP[1]                     # patch and cable share one wall
END_SLOPE = 65.0                  # ends of the pad; 45 would make the rigid part 47 long
NAPES = (52 + STRAP_T, 90 + STRAP_T)    # top face of the strap on the tightest and flattest ridge
END_X = CUP[0] + 1.25 / np.sin(np.radians(END_SLOPE)) + (BACK + PATCH[2]) / np.tan(np.radians(END_SLOPE))   # at z = 0
END_TOE, SIDE_TOE = -0.4, 2.2     # tops of the blunt edges at the foot of the ramps
JOINT = (12.0, 5.0, 4.0)          # U.FL plug in its socket
JOINT_Y = PATCH_Y - CUP[1] - JOINT[1] / 2 - 0.05
LEAD = (COAX + 0.75, 3.5)          # groove for the coax round the patch: width, depth
LEAD_X, LEAD_R = CUP[0] + 1.15, 5.0    # centre line; the coax bends at 2.5 diameters, so use a thin flexible one
KEEP_Y, KEEP_H = (-21.5, 3.5), 5.0      # TPU strips sewn over the pad's ends
KEEP_X, KEEP_BEND = 33.0, NAPES[1]      # far edge; ridge the lap is shaped for: it only opens on tighter ones
KEY_X, KEY_W = END_X - 1.7, 6.0   # teeth that stop the pad sliding along the spine
CUT_X, CUT_LEAN = END_X + 2.0, 36.0     # pad end of the cover, cut on a slant so it laps the pad. Fill the joint with silicone


def along(cs, x0, x1):
    """Y, Z section to a bar along X."""
    return cs.extrude(x1 - x0).rotate((90, 0, 90)).translate((x0, 0, 0))


def poly(points):
    """Polygon from points in either direction."""
    p = np.asarray(points, float)
    area = np.dot(p[:, 0], np.roll(p[:, 1], -1)) - np.dot(p[:, 1], np.roll(p[:, 0], -1))
    return CS([p if area > 0 else p[::-1]])


def across(points, y0, y1):
    """X, Z polygon to a bar along Y."""
    return poly(points).extrude(y1 - y0).rotate((90, 0, 0)).translate((0, y1, 0))


def pipe(points, d):
    """Round cable through 3D points."""
    ball = [M.sphere(d / 2, 24).translate(tuple(p)) for p in points]
    return add((a + b).hull() for a, b in zip(ball, ball[1:]))


def on_nape(s, r):
    """Bend a soft part drawn on a flat strap over a ridge; r is the radius of the strap's top face."""
    return s.refine_to_length(2.0).warp_batch(lambda p: np.c_[(r + p[:, 2]) * np.sin(p[:, 0] / r), p[:, 1], (r + p[:, 2]) * np.cos(p[:, 0] / r) - r])


# ----------------------------------------------------------------- saddles
def arch_drop(x, radius):
    return radius - np.sqrt(radius ** 2 - np.square(x))


def swell(x, y, clamp):
    """Smooth rise round each screw head, zero elsewhere."""
    d = np.min([np.hypot(x - a, y - b) for a, b in clamp], axis=0)
    return SWELL * 0.5 * (1 + np.cos(np.pi * np.clip((d - SWELL_IN) / (SWELL_OUT - SWELL_IN), 0, 1)))


def saddle(clamp, ride, radius, bumps):
    """Neck-side clamp: ride thick in the middle, one smooth face, no holes but the screws.
    The plastic outside the strap carries load only at the screws, so it is cut back to the waist."""
    hx = clamp[-1][0] + EAR
    shape = rr(2 * hx, 2 * WAIST, EAR) + add(dot(x, y, EAR) for x, y in clamp)
    shape = grow(grow(shape, 16), -16)
    flat = ex(shape, -ride + ROUND, ride - ROUND) if ride > ROUND else M()
    for a, b in steps(0, ROUND, 0.2):                           # one print layer per step
        inset = ROUND - np.sqrt(ROUND ** 2 - (ROUND - (a + b) / 2) ** 2)
        flat += ex(grow(shape, -inset), -ride + a, b - a)

    def bend(p):
        deep = arch_drop(p[:, 0], radius) + (swell(p[:, 0], p[:, 1], clamp) if bumps else 0)
        return np.c_[p[:, :2], p[:, 2] - deep * np.clip(-p[:, 2] / max(ride - ROUND, 0.4), 0, 1) - STRAP_T]   # keeps the edge round
    s = flat.refine_to_length(1.5).warp_batch(bend)
    for sx in (-1, 1):
        s -= across([(sx * (hx - LEAVE - 1), 1 - STRAP_T), (sx * (hx + 1), 1 - STRAP_T), (sx * (hx + 1), -STRAP_T - LEAVE - 1)],
                    -STRAP_W / 2 - 0.5, STRAP_W / 2 + 0.5)
    for x, y in clamp:
        s -= pin(x, y, -40, CLEAR_D, 40) + pin(x, y, -STRAP_T - SEAT - 30, POCKET_D, 30)
    return s


# ------------------------------------------------------------------ throat
shoe_cavity = ex(rr(BAR[0] + 1, BAR[1] + 1, 1), 0, SHOE_DEPTH)


def shoe_outside():
    shape = rr(BAR[0] + 1 + 2 * SHOE_WALL, BAR[1] + 1 + 2 * SHOE_WALL, 3) + add(dot(x, y, 4.0) for x, y in THROAT_CLAMP)
    top = SHOE_DEPTH + SHOE_FLOOR
    shape = grow(grow(shape, 6), -6)
    s = chamfer(shape, 0, top, SHOE_EDGE).mirror((0, 0, 1)).translate((0, 0, top)) ^ ex(shape, SHOE_RIM, 40)
    return s + add(ex(grow(shape, np.sqrt(SHOE_RIM ** 2 - (SHOE_RIM - b) ** 2) - SHOE_RIM), a, b - a) for a, b in steps(0, SHOE_RIM, 0.2))


def throat_shoe():
    """Tray for the bar. The strap and saddle close it, so it has no lid."""
    s = shoe_outside() - shoe_cavity - box(0, 0, -1, BAR[0] + 1, BAR[1] + 1, 1.5) ^ box(0, 0, 0, 200, 200, 40)
    for x, y in THROAT_CLAMP:
        s -= pin(x, y, -1, INSERT_D, INSERT_HOLE + 1)
    for sx in (-1, 1):                                          # water runs round the bar, along a groove and out
        s -= box(sx * GUTTER_X, 0, SHOE_DEPTH - 1, GUTTER[0], BAR[1] + 1, 1 + GUTTER[1])
        s -= add(pin(sx * GUTTER_X, y, SHOE_DEPTH - 1, 4.0, 9) for y in (-42, 42))
    return s


# -------------------------------------------------------------- cable cover
def pod_edge(girth):
    """X of the pod's upper edge from the ridge."""
    return SITE * girth - POD_X / 2


JOG_L = np.sqrt(4 * JOG_R * (JOG_Y - LANE_Y) - (JOG_Y - LANE_Y) ** 2)
JOG_A = np.arcsin(JOG_L / 2 / JOG_R)                            # steepest angle of the side step


def line(u, girth):
    """x, y, angle of the cable u along it from the pod's edge: arc out, arc back, then straight on LANE_Y."""
    a = JOG_R * JOG_A
    t = np.where(u < a, u / JOG_R, np.clip(JOG_A - (u - a) / JOG_R, 0, None))
    q = np.where(u < a, JOG_R * np.sin(t), JOG_L - JOG_R * np.sin(t) + np.clip(u - 2 * a, 0, None))
    y = np.where(u < a, JOG_Y - JOG_R * (1 - np.cos(t)), LANE_Y + JOG_R * (1 - np.cos(t)))
    return pod_edge(girth) - q, y, t


def dip(u, girth):
    """How far the cable has dropped toward the groove, u along it from the pod's edge. The tube is
    beside the strap here. The hide curves away under the flat pod, which takes up part of the drop."""
    away = bal.Neck(girth).gap(SITE * girth, -POD_X / 2)
    return (BORE_Z - CABLE_EDGE_Z - away) * 0.5 * (1 + np.cos(np.pi * np.clip(u / DIP, 0, 1)))


def run_length(girth, x):
    """Length of cable from the pod's edge to X = x on the straight part."""
    return pod_edge(girth) - x - JOG_L + 2 * JOG_R * JOG_A


bore = (dot(0, BORE_Z, BORE_R) + dot(*COAX_AT, COAX_R)).hull()
hump = (dot(0, BORE_Z, BORE_R + SKIN) + dot(*COAX_AT, COAX_R + SKIN) + poly([(HUMP_FOOT[0], 0), (HUMP_FOOT[1], 0), (0, 1)])).hull() ^ CS.square((40, 40)).translate((-20, 0))
COVER_H = hump.bounds()[3]


def end_x(z):
    """The pad's sloping end."""
    return END_X - np.asarray(z) / np.tan(np.radians(END_SLOPE))


def cover(girth, fitted=True):
    """TPU tube with a sewing strip, cut to suit one neck. The step from the strap to
    the pod's cable exit is printed in; the straight end is cut on a slant to lap the pad.
    It prints flat. Fitted, the tube beside the strap is pressed down to meet the pod."""
    xe, length = pod_edge(girth), run_length(girth, 8.0)

    def swept(cs):
        def bend(p):
            x, y, t = line(-p[:, 0], girth)
            return np.c_[x - p[:, 1] * np.sin(t), y + p[:, 1] * np.cos(t), p[:, 2] - fitted * dip(-p[:, 0], girth)]
        return along(cs, -length, 0).refine_to_length(2.0).warp_batch(bend)
    u = np.linspace(0, length, 300)
    x, y, t = line(u, girth)
    strip = poly(np.r_[np.c_[x, y], [(x[-1], FLANGE_Y[0]), (xe, FLANGE_Y[0])]])
    strip += CS.square((xe, FLANGE_Y[1] - FLANGE_Y[0])).translate((0, FLANGE_Y[0]))
    strip ^= CS.square((xe - NOSE, 100))
    strip = grow(grow(strip, -3), 3)
    side = lambda v: np.c_[x - v * np.sin(t), y + v * np.cos(t)]
    tube = poly(np.r_[side(HUMP_FOOT[0]), side(HUMP_FOOT[1])[::-1]])
    holes = [dot(hx, hy, SEW_D / 2) for hx in np.arange(xe - NOSE - 5, END_X + 3, -SEW_PITCH) for hy in SEW_Y]
    s = swept(hump) + ex(strip, 0, FLANGE_T) - swept(bore + CS.square((SLIT, 2)).translate((-SLIT / 2, -0.5)))
    s -= add(ex(h, -1, 9) for h in holes if (h ^ tube).area() < 1e-3)
    lean = np.tan(np.radians(CUT_LEAN))
    return s - across([(-99, -1), (CUT_X + lean, -1), (CUT_X - 30 * lean, 30), (-99, 30)], -50, 90)


# ---------------------------------------------------------------- nape pad
def lead_line(r=LEAD_R):
    """Coax from the joint, round the patch and into the tracker side cover. X, Y."""
    a = np.linspace(0, np.pi / 2, 13)
    y0, y1 = JOINT_Y, LANE_Y + COAX_AT[0]
    return np.r_[[(JOINT[0] / 2 + COAX / 2 + 0.05, y0)], np.c_[LEAD_X - r + r * np.sin(a), y0 + r - r * np.cos(a)],
                 np.c_[LEAD_X + r - r * np.cos(a), y1 - r + r * np.sin(a)]]


def pad_outside():
    side = PATCH_Y - CUP[1] - JOINT[1] - 0.15 - (JOINT[2] + 0.2) - WALL * 2 ** 0.5       # 45 degree ramp clear of the joint
    lane = LANE_Y + BORE_Z + (BORE_R + SKIN) * 2 ** 0.5                                  # and of the cable
    cs = poly([(side + SIDE_TOE + 1.5, -3), (lane - SIDE_TOE - 1.5, -3), (lane - SIDE_TOE, SIDE_TOE), (lane - PAD_H, PAD_H),
               (side + PAD_H, PAD_H), (side + SIDE_TOE, SIDE_TOE)])
    x0, x1 = float(end_x(END_TOE)), float(end_x(PAD_H))
    ends = across([(-x0, -3), (x0, -3), (x0, END_TOE), (x1, PAD_H), (-x1, PAD_H), (-x0, END_TOE)], -90, 90)
    plan = ex(rr(2 * x0, lane - side - 2 * SIDE_TOE, 4).translate((0, (side + lane) / 2)), -5, 40)
    return along(cs, -40, 40) ^ ends ^ plan - strap_over(NAPES[1])      # the foot follows the flattest ridge


def strap_over(r):
    """Everything below the strap's top face on a ridge."""
    return M.cylinder(200, r, quality=512).translate((0, 0, -100)).rotate((90, 0, 0)).translate((0, 0, -r))


def pad_cavity():
    """All of it opens toward the strap, so the pad prints roof down with nothing to hold up."""
    cup = box(0, PATCH_Y, -5, 2 * CUP[0], 2 * CUP[1], 5 + BACK + PATCH[2])
    cup += box(0, PATCH_Y, 0, PATCH[0] - 2, PATCH[1] - 2, PAD_H - ROOF)                  # the patch rests on a 1 mm ledge
    joint = box(0, PATCH_Y - CUP[1], -5, JOINT[0] + 0.6, 2 * JOINT[1] + 0.3, 5 + JOINT[2] + 0.2)
    p = lead_line()
    slack = np.r_[p[:14], [(LEAD_X, 6.0)]] * [-1, 1]              # room at the other end for the patch's spare 50 mm lead
    lead = ex(add((dot(*a, LEAD[0] / 2) + dot(*b, LEAD[0] / 2)).hull() for q in (p, slack) for a, b in zip(q, q[1:])), -5, 5 + LEAD[1])
    lane = along((dot(LANE_Y, BORE_Z, BORE_R) + dot(LANE_Y, -5, BORE_R)).hull(), -40, 40)
    return cup + joint + lead + lane


def key_cuts(gap=0.0):
    """Notches in the pad's ends for the keeper teeth."""
    mid = sum(KEEP_Y) / 2
    return add(box(sx * (KEY_X + gap + 10), mid + sy * 7.5, -5, 20, KEY_W - 2 * gap, 25) for sx, sy in product((-1, 1), repeat=2))


def nape_pad():
    return pad_outside() - pad_cavity() - key_cuts()


def keeper():
    """TPU strip sewn beside each end of the pad. It laps the sloping end and holds it down. Same part both ends."""
    y0, y1 = KEEP_Y
    s = across([(KEY_X - 4, 0), (KEEP_X, 0), (KEEP_X, 1.4), (25.0, KEEP_H), (KEY_X - 4, KEEP_H)], y0, y1)
    s ^= ex(rr(40, y1 - y0, 4).translate((KEEP_X - 20, (y0 + y1) / 2)), -1, 20)
    a = np.degrees(END_X / KEEP_BEND)                            # the pad as the strap sees it beside its end
    pad = pad_outside() - key_cuts(0.2)
    seen = pad.translate((-KEEP_BEND * np.sin(np.radians(a)) + 0.7, 0, KEEP_BEND * (1 - np.cos(np.radians(a))) - 0.3)).rotate((0, -a, 0))
    s -= seen.translate((END_X, 0, 0)) + box(0, 0, -1, 2 * KEY_X - 4, 90, 1.5)
    return s - add(pin(hx, hy, -1, SEW_D, 9) for hx in (26.0, 30.0) for hy in np.linspace(y0 + 3, y1 - 3, 5))


_cover = cover(max(bal.NECKS.values()), False)
# name: (shape, printed per collar, flip onto its print face). B parts are mirrored for the battery side.
PARTS = {
    "PodSaddle": (saddle(CLAMP, RIDE, ARCH_POD, True), 2, True),
    "ThroatShoe": (throat_shoe(), 1, True),
    "ThroatSaddle": (saddle(THROAT_CLAMP, THROAT_RIDE, ARCH_THROAT, False), 1, True),
    "NapePad": (nape_pad(), 1, True),
    "NapeKeeper": (keeper(), 2, False),
    "CableCover": (_cover, 1, False),                           # long enough for the largest neck
    "CableCoverB": (_cover.mirror((1, 0, 0)), 1, False),
}
TPU = {"NapeKeeper", "CableCover", "CableCoverB"}


# ------------------------------------------------------------- bought parts
def clamp_screws(t=STRAP_T):
    return add(screw(x, y, -t - SEAT, CLAMP_SCREW) for x, y in CLAMP)


def throat_screws(t=STRAP_T):
    return add(screw(x, y, -t - SEAT, CLAMP_SCREW) for x, y in THROAT_CLAMP)


def throat_contents():
    return {"steel": box(0, 0, 0.2, *BAR)}


def nape_contents(girth=max(bal.NECKS.values())):
    """Cables are drawn from pod edge to pod edge and climb onto the covers' floors."""
    def climb(x, low, high):
        t = np.clip((x - 10) / 9, 0, 1)
        return low + (high - low) * t * t * (3 - 2 * t)
    u = np.linspace(0, run_length(girth, 0), 160)
    x, y, t = line(u, girth)
    half = pipe(np.c_[x, y, climb(x, CABLE / 2 + 0.05, BORE_Z) - dip(u, girth)], CABLE)
    p = lead_line()
    k = x > p[-1, 0] + 1
    out = np.c_[x - COAX_AT[0] * np.sin(t), y + COAX_AT[0] * np.cos(t)][k][::-1]
    low = np.r_[np.zeros(len(p)), dip(u, girth)[k][::-1]]
    p = np.r_[p, out]
    coax = pipe(np.c_[p, climb(np.where(p[:, 1] > 5, p[:, 0], 0), COAX / 2 + 0.05, COAX_AT[1]) - low], COAX)
    return {"patch": box(0, PATCH_Y, BACK - 0.01, *PATCH), "cable": half + half.mirror((1, 0, 0)),
            "coax": coax, "joint": box(0, JOINT_Y, 0.1, *JOINT)}


# ------------------------------------------------------------------ checks
def unsupported(a, layer=0.2, reach=0.25, bridge=7.0):
    """cm2 a printer must hold up, as in ../../pannier/cad/verify.py: each layer beyond the
    one below plus reach (just over 45 degrees), ignoring strips narrower than bridge."""
    s = M(m.Mesh(a.vertices.astype("f"), a.faces.astype("uint32")))
    total, below = 0.0, s.slice(layer / 2)
    for z in np.arange(1.5 * layer, a.bounds[1, 2], layer):
        now = s.slice(float(z))
        total += grow(grow(now - grow(below, reach), -bridge / 2), bridge / 2).area()
        below = now
    return total / 100


def main():
    failures = []

    def ok(name, good, detail=""):
        print(("PASS " if good else "FAIL ") + name + (f"  {detail}" if detail != "" else ""))
        if not good:
            failures.append(name)

    def clashes(solids):
        return [(a, b, round(v, 2)) for (a, s), (b, t) in combinations(solids.items(), 2) if (v := (s ^ t).volume()) > 1e-2]

    P = {k: v[0] for k, v in PARTS.items()}
    necks = {k: bal.Neck(v) for k, v in bal.NECKS.items()}

    print("Pod saddle")
    for t in (3.0, 4.0):
        up = lambda s: s.translate((0, 0, STRAP_T - t))
        strap = box(0, 0, -t, POD_X, STRAP_W, t)
        h = clashes({"saddle": up(P["PodSaddle"]), "strap": strap, "screws": clamp_screws(t)})
        h += clashes({"shoe": P["ThroatShoe"], "saddle": up(P["ThroatSaddle"]), "strap": strap, "screws": throat_screws(t), **throat_contents()})
        ok(f"nothing overlaps on a {t:.0f} mm strap, pod and throat", not h, h or f"screws reach {CLAMP_SCREW - SEAT - t:.0f} mm past the strap")
    for name, clamp in (("PodSaddle", CLAMP), ("ThroatSaddle", THROAT_CLAMP)):
        low = -STRAP_T - SEAT - 1.65                            # face of the screw head
        rim = ex(add(dot(x, y, POCKET_D / 2 + 0.2) - dot(x, y, POCKET_D / 2) for x, y in clamp), low - 0.1, 0.1)
        ok(f"{name}: screw heads sit at least 0.1 below the face all round", (rim - P[name]).volume() < 0.02 * rim.volume(), f"{(rim ^ P[name]).volume() / rim.volume():.0%} of the rim")
        b = P[name].bounding_box()
        print(f"     {name}: {b[3] - b[0]:.1f} round the neck x {b[4] - b[1]:.1f} x {b[5] - b[2]:.1f}, thinnest {-STRAP_T - (P[name] ^ box(0, 0, -40, 1, 1, 40)).bounding_box()[2]:.2f}")
    ok("pod saddle stays inside its space", max(map(abs, np.array(P["PodSaddle"].bounding_box())[[0, 3]])) <= 38.01 and P["PodSaddle"].bounding_box()[4] <= 34.51)
    ends = np.array([-POD_X / 2, POD_X / 2])
    for name, n in necks.items():
        s = SITE * n.girth
        r = float(n.at(s)[3])
        x = np.linspace(-36, 36, 73)                            # the edge radius starts at 36
        off = np.array([n.gap(s, e) for e in x]) - arch_drop(x, ARCH_POD)
        press = max(SWELL - n.gap(s, e) + arch_drop(e, ARCH_POD) for e in (-33.6, 33.6))
        ok(f"{name} neck: saddle arch is flatter than the hide", r <= ARCH_POD and off.min() > -0.05, f"hide radius {r:.0f}, arch {ARCH_POD:.0f}, edge gap {off[0]:.1f} up, {off[-1]:.1f} down")
        ok(f"{name} neck: screw swellings press in no more than 0.8", press <= 0.8, f"{press:+.2f} mm")
        floor = [n.gap(s, e) + RIDE + STRAP_T for e in ends]
        print(f"     {name} neck: pod floor to hide {RIDE + STRAP_T:.0f} in the middle, {floor[0]:.1f} at the upper edge, {floor[1]:.1f} at the lower")

    print("Throat")
    steel = throat_contents()["steel"]
    shut = P["ThroatSaddle"] + box(0, 0, -STRAP_T, 70, 44, STRAP_T)
    ok("strap and saddle close the tray", (lift(steel, -10) ^ shut).volume() > 1000)
    loose = steel.translate((0, 0, -2))                         # screws backed out by 2 mm
    ok("bar cannot slide out with the screws 2 mm loose", all((loose.translate(d) ^ P["ThroatShoe"]).volume() > 50 for d in ((2, 0, 0), (-2, 0, 0), (0, 2, 0), (0, -2, 0))))
    out = box(0, 0, 0, 200, 200, 40) - shoe_outside()
    near = out.min_gap(shoe_cavity, 9)
    ok("tray wall", near >= WALL, f"{near:.2f} mm")
    ok("floor under the drain groove", SHOE_FLOOR - GUTTER[1] >= WALL - 1e-6, f"{SHOE_FLOOR - GUTTER[1]:.1f} mm")
    under = [float(n.at(n.girth / 2)[3]) for n in necks.values()]
    ok("throat saddle never digs in", max(under) <= ARCH_THROAT + 0.5, "hide radius " + ", ".join(f"{r:.0f}" for r in under))
    print(f"     hide to the bottom of the shoe {THROAT_RIDE + STRAP_T + P['ThroatShoe'].bounding_box()[5]:.1f}, steel {steel.volume() * STEEL:.0f} g")

    print("Nape")
    girth = max(bal.NECKS.values())
    keep, pad = P["NapeKeeper"], P["NapePad"]
    near_pad = box(0, 0, -5, 110, 120, 30)
    soft = {k: v ^ near_pad for k, v in nape_contents().items() if k not in ("patch", "joint")}
    soft |= {"keeper": keep, "keeper B": keep.mirror((1, 0, 0)), "cover": P["CableCover"] ^ near_pad, "cover B": P["CableCoverB"] ^ near_pad}
    nape = {"pad": pad, **nape_contents()}
    for r in NAPES:
        bent = {k: on_nape(v, r) for k, v in soft.items()}
        h = clashes({"pad": pad, "patch": nape["patch"], "joint": nape["joint"], "strap": strap_over(r - 0.15), **bent})
        ok(f"nothing overlaps on a {r - STRAP_T:.0f} ridge", not h, h or f"{(len(soft) + 4) * (len(soft) + 3) // 2} pairs")
        held = [(bent["keeper"] ^ pad.translate(d)).volume() for d in ((0, 0, 1.5), (0, 1, 0), (0, -1, 0))]
        ok("     keepers block the pad lifting 1.5 or sliding 1 mm", min(held) > 2, ", ".join(f"{v:.0f}" for v in held) + " mm3 in the way")
        lap = bent["cover"] ^ box(0, LANE_Y, 0, 60, 1, 30)
        print(f"     cover starts {lap.bounding_box()[0]:.1f} from the middle, pad's cable roof ends at {end_x(BORE_Z + BORE_R):.1f}; "
              f"pad ends lift {(NAPES[1] ** 2 - 400) ** .5 - NAPES[1] - ((r ** 2 - 400) ** .5 - r):.1f}, cable bends at {(r + CABLE / 2) / CABLE:.1f} diameters")
    turned = keep.translate((0, -sum(KEEP_Y) / 2, 0)).rotate((0, 0, 180)).translate((0, sum(KEEP_Y) / 2, 0))
    ok("one keeper print fits both ends", (turned - keep.mirror((1, 0, 0))).volume() < 1e-2)
    gap = pad.min_gap(nape["patch"].translate((0, 0, -0.5)), 5)
    face = BACK + PATCH[2]
    ok("patch has room at its sides", gap >= FIT - 0.01, f"{gap:.2f} mm, {AIR} mm of air on its face")
    ok("plastic over the patch", ROOF <= 1.6, f"{ROOF} mm")
    metal = max(nape[k].bounding_box()[5] for k in ("cable", "coax", "joint"))
    ok("no metal above the patch face", (box(0, PATCH_Y, face, 40, 2 * CUP[1], 20) ^ add(nape[k] for k in ("cable", "coax", "joint"))).volume() < 1e-3 and metal < face,
       f"highest cable {metal:.1f}, patch face {face:.1f}")
    b = pad.bounding_box()
    ok("pad is no more than 13 mm above the strap", b[5] <= 13, f"{b[5]:.1f} mm")
    ok("rigid part is 40 or shorter along the strap", b[3] - b[0] <= 40.05, f"{b[3] - b[0]:.1f} mm; along the spine {b[1]:.1f} to {b[4]:.1f}, strap edges at 22.0 to 25.4")
    near = (box(0, 0, 0, 200, 200, 40) - (pad_outside() - key_cuts())).min_gap(pad_cavity() ^ box(0, 0, 0, 2 * (LEAD_X + LEAD[0] / 2), 90, 40) - along(CS.square((14, 40)).translate((8, 0)), -40, 40), 9)
    ok("pad walls", near >= WALL - 0.01, f"{near:.2f} mm")

    print("Cable cover")
    thin = (grow(bore, WALL) - hump - CS.square((SLIT + 2.6, 9), True)).area()
    ok("cover walls", thin < 1e-3 and FLOOR >= WALL, f"{SKIN} over, {FLOOR} under")
    small = necks["small"]
    r = float(small.at(END_X)[3])
    strain = COVER_H + STRAP_T / 2
    worst = strain / (52 + STRAP_T / 2)
    ok("outer skin stretches 25% or less on a radius of 52", worst <= 0.25, f"{worst:.0%}; {strain / (r + STRAP_T / 2):.0%} where it really starts, hide radius {r:.0f}")
    ok("side bend at least 6 cable diameters", JOG_R / CABLE >= 6, f"{JOG_R / CABLE:.1f}, steepest {np.degrees(JOG_A):.0f} degrees")
    for name, n in necks.items():
        straight = pod_edge(n.girth) - JOG_L - END_X
        ok(f"{name} neck: cover reaches with its side step whole", straight >= 0, f"cut {pod_edge(girth) - pod_edge(n.girth):.0f} mm off, {straight:.0f} mm straight left, cable {2 * run_length(n.girth, 0):.0f} pod to pod")
    seams = [sum(1 for p in P["CableCover"].slice(FLANGE_T / 2).to_polygons() if len(p) > 20 and np.ptp(p, axis=0).max() < SEW_D + 0.1 and abs(p[:, 1].mean() - y) < 0.1) for y in SEW_Y]
    ok("cover is sewn along both sides", min(seams) >= 15, f"{seams[0]} and {seams[1]} stitch holes, outer row {22 - SEW_Y[1]:.1f} inside a 44 strap's edge")
    b = P["CableCover"].bounding_box()
    ok("cover fits a 256 bed", b[3] - b[0] < 250 and b[4] - b[1] < 250, f"{b[3] - b[0]:.0f} x {b[4] - b[1]:.0f}")

    print("Printing")
    total = 0.0
    for name, (s, count, flip) in PARTS.items():
        a = bed(s, flip)
        a.merge_vertices()
        grams = s.volume() * (TPU_G if name in TPU else PETG_G)
        total += grams * count
        over = unsupported(a)
        ok(f"{name}: one watertight body, nothing to support", a.is_volume and a.body_count == 1 and a.area_faces.min() > 0 and over <= 0.05,
           f"x{count} {grams:5.1f} g each, {a.extents[0]:.1f} x {a.extents[1]:.1f} x {a.extents[2]:.1f} high, overhang {over:.2f} cm2")
    print(f"     all printed parts, solid and uncut, {total:.0f} g; with the bar {total + steel.volume() * STEEL:.0f} g")
    print("PASS all nominal checks" if not failures else "FAILED: " + "; ".join(failures))
    return bool(failures)


if __name__ == "__main__":
    sys.exit(main())
