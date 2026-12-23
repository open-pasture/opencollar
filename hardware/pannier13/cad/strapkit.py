"""Everything on the Pannier 13A strap except the two pods. Millimetres.

Saddles and the throat shoe use the pod frame about the strap centre: strap from
Z = -STRAP_T to 0, pod or shoe above it. Nape parts are drawn on a flat strap
whose top face is Z = 0, X along the strap toward the tracker pod, Y along the
spine toward the pods' cable exits, patch centre at X = 0.

The nape is two parts. The Bridge is one soft TPU piece from pod to pod: a sheet
sewn to the strap, with a tube beside the strap that carries the cable straight
across. The PatchCap is hard and holds the GNSS patch. It goes in from below
through the Bridge's window, and its flange is trapped under the sewn sheet.

    python -B strapkit.py        checks every part, exits 1 if a limit is broken
"""
from itertools import combinations, product
import sys

import balance as bal
from shape import CLEAR_D, CS, INSERT_D, M, add, bed, box, chamfer, dot, ex, grow, lift, m, np, pin, rr, screw, steps
from spec import (ARCH_POD, ARCH_THROAT, BAR, CABLE, CABLE_EDGE_Z, CLAMP, CLAMP_SCREW, COAX, COAX_AT, EXIT, GAP, LEAD_GAP, PAD, PATCH, POD_AT,
                  POD_X, RIDE, SEAT, STEEL, STRAP_T, STRAP_W, STRAP_Y)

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
THROAT_CLAMP = list(product((-30.6, 30.6), (-30.0, 30.0)))    # as close to the bar as the inserts allow
THROAT_RIDE = 2.0                 # the arch is 5 deep at the screws, so the middle can be thinner than RIDE
SHOE_FLOOR, SHOE_WALL, SHOE_EDGE = 1.8, 2.4, 1.6              # skin under the bar, side wall, outer chamfer
SHOE_RIM = 1.2                    # radius on the rim that faces the hide
BAR_ROOM = 2.0                    # paint and heat-shrink: 1 mm a side
SHOE_DEPTH = BAR[2] + 1.5
INSERT_HOLE = 5.5                 # the longest screw reaches 4.0
GUTTER_X, GUTTER = 15.0, (3.0, 0.6)     # two drain grooves under the bar: place, width and depth

# --------------------------------------------------------------- patch cap
ROOF, AIR, BACK = 1.6, 0.6, 0.8   # over the patch, clear gap on its face, silicone behind it
FIT = 0.3                         # round the patch
SIDE = 1.25                       # cap walls
CAP_H = BACK + PATCH[2] + AIR + ROOF
CUP = (PATCH[0] / 2 + FIT, PATCH[1] / 2 + FIT)                # half sizes of the patch cavity
PATCH_Y = -3.0                    # puts the cap, with the lead's joint beside the patch, central on the strap
JOINT = (12.0, 5.0, 4.0)          # U.FL plug in its socket
BAY = (26.0, JOINT[1] + 0.35, JOINT[2] + 0.2)                 # joint and the patch's folded spare lead
JOINT_Y = PATCH_Y + CUP[1] + BAY[1] / 2
CAP_X = CUP[0] + SIDE             # half length along the strap: 31 is all that is rigid over the ridge
CAP_Y = (PATCH_Y - CUP[1] - SIDE, PATCH_Y + CUP[1] + BAY[1] + SIDE)
FLANGE, LIP = 3.5, 1.4            # flange past the cap on both Y sides: width, edge. 45 degrees above, so it prints
CAP_EDGE = 1.5                    # chamfer round the top
NAPES = (52 + STRAP_T, 90 + STRAP_T)    # top face of the strap on the tightest and flattest ridge

# ------------------------------------------------------------------ bridge
CABLE_Y = EXIT["tracker"] - STRAP_Y["tracker"]                # both pods' cable exits, from the strap centre
FLOOR, SKIN = 1.6, 1.25           # under and over the cable. The coax hangs lower and keeps 1.2 under it
BORE_R, COAX_R = CABLE / 2 + LEAD_GAP, COAX / 2 + LEAD_GAP
BORE_Z = FLOOR + BORE_R
COAX_AT = (COAX_AT[0], BORE_Z + COAX_AT[1])       # tucks under the side of the cable
SLIT = 0.8                        # press the cable in through the floor; nothing is threaded
HUMP_FOOT = (-6.6, 5.6)           # width of the tube at the strap, from the cable
REACH = 3.5                       # the pods stand off the hide, so the cable spans this much more than the strap at each end
TUBE_X = GAP / 2 - 0.5            # the tube still fits between the pods with the strap flat. Silicone fills the few mm that open on a neck
SLOT, SLOT_PITCH, SLOT_H = 1.4, 7.0, 5.0          # cuts across the tube's floor, so it bends over the neck without springing back
SHEET, SHEET_X, SHEET_Y = 1.4, GAP / 2 - 10, CAP_Y[0] - FLANGE - 2.2      # the strap climbs onto the saddle past SHEET_X
SEW_X, SEW_Y, SEW_D = (22.0, 27.0), np.linspace(-19, 19, 6), 1.6
WINDOW = 0.3                      # round the cap
COLLAR_H, COLLAR_X = 7.5, 20.0    # slope round the cap that sheds rubbing, and its foot along the strap
WEB_H = 5.0                       # between the cap and the tube, over the coax
LEAD, LEAD_R = (COAX + 0.75, 3.5), 5.0  # coax groove: width, depth. It bends at 2.5 diameters, so use a thin flexible one
STIFF = (CAP_X + 1, 22.0)         # the bridge is flat along the cap and follows the strap from here on
DIP = 26.0                        # length over which the tube moves to meet the groove under the pod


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


def ridge(r):
    """X and Z of a point over a round ridge; r is the radius of the strap's top face."""
    return lambda x, z: ((r + z) * np.sin(x / r), (r + z) * np.cos(x / r) - r)


def fit(p, curve):
    """Bend points of a soft nape part, drawn flat, onto the strap. curve maps X, Z to the neck. The cap
    is rigid, so the bridge stays flat round it and then runs down to where it is sewn. The tube is
    clear of the cap and follows the neck all the way."""
    a = np.abs(p[:, 0])
    w = np.clip((a - STIFF[0]) / (STIFF[1] - STIFF[0]), 0, 1)
    w = np.maximum(w * w * (3 - 2 * w), np.clip((p[:, 1] - CAP_Y[1] - FLANGE) / (CABLE_Y + HUMP_FOOT[0] - CAP_Y[1] - FLANGE), 0, 1))
    x, z = curve(p[:, 0], p[:, 2])
    return np.c_[(1 - w) * p[:, 0] + w * x, p[:, 1], (1 - w) * p[:, 2] + w * z]


def on_nape(s, curve):
    return s.refine_to_length(2.0).warp_batch(lambda p: fit(p, curve))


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
shoe_cavity = ex(rr(BAR[0] + BAR_ROOM, BAR[1] + BAR_ROOM, 1), 0, SHOE_DEPTH)


def shoe_outside():
    shape = rr(BAR[0] + BAR_ROOM + 2 * SHOE_WALL, BAR[1] + BAR_ROOM + 2 * SHOE_WALL, 3) + add(dot(x, y, 4.0) for x, y in THROAT_CLAMP)
    top = SHOE_DEPTH + SHOE_FLOOR
    shape = grow(grow(shape, 6), -6)
    s = chamfer(shape, 0, top, SHOE_EDGE).mirror((0, 0, 1)).translate((0, 0, top)) ^ ex(shape, SHOE_RIM, 40)
    return s + add(ex(grow(shape, np.sqrt(SHOE_RIM ** 2 - (SHOE_RIM - b) ** 2) - SHOE_RIM), a, b - a) for a, b in steps(0, SHOE_RIM, 0.2))


def throat_shoe():
    """Tray for the bar. The strap and saddle close it, so it has no lid."""
    s = shoe_outside() - shoe_cavity - box(0, 0, -1, BAR[0] + BAR_ROOM, BAR[1] + BAR_ROOM, 1.5) ^ box(0, 0, 0, 200, 200, 40)
    for x, y in THROAT_CLAMP:
        s -= pin(x, y, -1, INSERT_D, INSERT_HOLE + 1)
    for sx in (-1, 1):                                          # water runs round the bar, along a groove and out
        s -= box(sx * GUTTER_X, 0, SHOE_DEPTH - 1, GUTTER[0], BAR[1] + BAR_ROOM, 1 + GUTTER[1])
        s -= add(pin(sx * GUTTER_X, y, SHOE_DEPTH - 1, 4.0, 9) for y in (-42, 42))
    return s


# --------------------------------------------------------------- patch cap
def strap_over(r):
    """Everything below the strap's top face on a ridge."""
    return M.cylinder(200, r, quality=512).translate((0, 0, -100)).rotate((90, 0, 0)).translate((0, 0, -r))


def cap_section(room=0.0):
    """Y, Z outline of the cap with its flanges."""
    y0, y1, up = CAP_Y[0] - room, CAP_Y[1] + room, room * (2 ** 0.5 - 1)
    return poly([(y0 - FLANGE, -4), (y1 + FLANGE, -4), (y1 + FLANGE, LIP + up), (y1, LIP + FLANGE + up), (y1, CAP_H - CAP_EDGE),
                 (y1 - CAP_EDGE, CAP_H), (y0 + CAP_EDGE, CAP_H), (y0, CAP_H - CAP_EDGE), (y0, LIP + FLANGE + up), (y0 - FLANGE, LIP + up)])


def cap_outside():
    ends = [(-CAP_X, -4), (CAP_X, -4), (CAP_X, CAP_H - CAP_EDGE), (CAP_X - CAP_EDGE, CAP_H), (CAP_EDGE - CAP_X, CAP_H), (-CAP_X, CAP_H - CAP_EDGE)]
    return along(cap_section(), -CAP_X, CAP_X) ^ across(ends, -90, 90)


def lead_line(r=LEAD_R):
    """Coax from the joint to its place beside the cable. X, Y."""
    a = np.linspace(0, np.pi / 2, 13)
    x0, y0, y1 = JOINT[0] / 2 + COAX / 2 + 0.05, JOINT_Y, CABLE_Y + COAX_AT[0]
    return np.r_[np.c_[x0 + r * np.sin(a), y0 + r - r * np.cos(a)], np.c_[x0 + 2 * r - r * np.cos(a), y1 - r + r * np.sin(a)]]


def lead_groove():
    """Open toward the strap, and the same to both sides so that neither part has a wrong way round."""
    p = lead_line()
    p = np.r_[[(0, p[0, 1])], p, [(p[-1, 0] + 6, p[-1, 1])]]
    g = ex(add((dot(*a, LEAD[0] / 2) + dot(*b, LEAD[0] / 2)).hull() for a, b in zip(p, p[1:])), -5, 5 + LEAD[1])
    return g + g.mirror((1, 0, 0))


def patch_cap():
    """All of it opens toward the strap, so it prints roof down with nothing to hold up."""
    s = cap_outside() - strap_over(NAPES[1])                      # the foot follows the flattest ridge
    s -= box(0, PATCH_Y, -5, 2 * CUP[0], 2 * CUP[1], 5 + BACK + PATCH[2])
    s -= box(0, PATCH_Y, 0, PATCH[0] - 2, PATCH[1] - 2, CAP_H - ROOF)                    # the patch rests on a 1 mm ledge
    return s - box(0, JOINT_Y - 1, -5, BAY[0], BAY[1] + 2, 5 + BAY[2]) - lead_groove()


# ------------------------------------------------------------------ bridge
bore = (dot(0, BORE_Z, BORE_R) + dot(*COAX_AT, COAX_R)).hull()
hump = (dot(0, BORE_Z, BORE_R + SKIN) + dot(*COAX_AT, COAX_R + SKIN) + poly([(HUMP_FOOT[0], 0), (HUMP_FOOT[1], 0), (0, 1)])).hull() ^ CS.square((40, 40)).translate((-20, 0))
BRIDGE_H = hump.bounds()[3]


def bridge():
    """One TPU piece from pod to pod. Prints floor down as drawn."""
    y1 = CABLE_Y + HUMP_FOOT[0] + 2
    plan = rr(2 * SHEET_X, y1 - SHEET_Y + 8, 4).translate((0, (SHEET_Y + y1 + 8) / 2)) ^ CS.square((200, 200)).translate((-100, y1 - 200))
    tube = CS.square((2 * TUBE_X, HUMP_FOOT[1] - HUMP_FOOT[0])).translate((-TUBE_X, CABLE_Y + HUMP_FOOT[0]))
    plan = grow(grow(plan + tube, 3), -3) ^ CS.square((2 * TUBE_X, 200)).translate((-TUBE_X, -100))      # round the inside corners
    lip = CAP_Y[1] + FLANGE + LIP + 2.6                          # the slope's Y + Z on the cable side
    ring = [(SHEET_Y, 0), (SHEET_Y, 1.8), (SHEET_Y - 1.8 + COLLAR_H, COLLAR_H), (lip - COLLAR_H, COLLAR_H), (lip, 0)]
    far = [(-COLLAR_X, 0), (COLLAR_X, 0), (COLLAR_X, SHEET), (CAP_X + SIDE, COLLAR_H), (-CAP_X - SIDE, COLLAR_H), (-COLLAR_X, SHEET)]
    web = across([(-24, 0), (24, 0), (24, SHEET), (24 - WEB_H + SHEET, WEB_H), (WEB_H - SHEET - 24, WEB_H), (-24, SHEET)], lip - WEB_H - 1, y1 + 1)
    tube = along(hump.translate((CABLE_Y, 0)), -TUBE_X, TUBE_X)
    s = ex(plan, 0, SHEET) + web + (along(poly(ring), -40, 40) ^ across(far, -90, 90)) + tube
    s -= along(cap_section(WINDOW), -CAP_X - WINDOW, CAP_X + WINDOW) + lead_groove()
    s -= along((bore + CS.square((SLIT, 2)).translate((-SLIT / 2, -0.5))).translate((CABLE_Y, 0)), -90, 90)
    for x in np.arange(-5, 6) * SLOT_PITCH:                      # beside the web only the cable's side is cut: the coax side ties the tube on
        y0 = CABLE_Y + (HUMP_FOOT[0] - 1 if abs(x) > 25 else -1)
        s -= box(x, (y0 + CABLE_Y + 9) / 2, -1, SLOT, CABLE_Y + 9 - y0, 1 + SLOT_H)
    return s - add(pin(sx * x, y, -1, SEW_D, 9) for sx, x, y in product((-1, 1), SEW_X, SEW_Y))


def dip(x, girth):
    """How far the tube moves down to meet the groove, at X on the strap. The hide curves away under
    the flat pod by nearly the same amount, so this is about 1 mm or less."""
    away = bal.Neck(girth).gap(POD_AT, -POD_X / 2)
    return (BORE_Z - CABLE_EDGE_Z - away) * 0.5 * (1 + np.cos(np.pi * np.clip((GAP / 2 - np.abs(x)) / DIP, 0, 1)))


def settle(s, girth):
    """The bridge as fitted: its tube ends meet the pods."""
    y = CABLE_Y + HUMP_FOOT[0]
    return s.refine_to_length(2.0).warp_batch(lambda p: np.c_[p[:, :2], p[:, 2] - dip(p[:, 0], girth) * np.clip((p[:, 1] - y + 8) / 8, 0, 1)])


# name: (shape, printed per collar, flip onto its print face)
PARTS = {
    "PodSaddle": (saddle(CLAMP, RIDE, ARCH_POD, True), 2, True),
    "ThroatShoe": (throat_shoe(), 1, True),
    "ThroatSaddle": (saddle(THROAT_CLAMP, THROAT_RIDE, ARCH_THROAT, False), 1, True),
    "PatchCap": (patch_cap(), 1, True),
    "Bridge": (bridge(), 1, False),
}
TPU = {"Bridge"}


# ------------------------------------------------------------- bought parts
def clamp_screws(t=STRAP_T):
    return add(screw(x, y, -t - SEAT, CLAMP_SCREW) for x, y in CLAMP)


def throat_screws(t=STRAP_T):
    return add(screw(x, y, -t - SEAT, CLAMP_SCREW) for x, y in THROAT_CLAMP)


def throat_contents():
    return {"steel": box(0, 0, 0.2, *BAR)}


def rise(neck, s):
    """How far the strap's underside is off the hide: on the neoprene at the ridge, and where it climbs onto each saddle."""
    s = np.abs((np.asarray(s, float) + neck.girth / 2) % neck.girth - neck.girth / 2)
    ease = lambda t: (t := np.clip(t, 0, 1)) * t * (3 - 2 * t)
    pad = RIDE + ease((GAP / 2 - s) / (GAP / 2 - 16)) * (PAD[2] - RIDE)             # from the saddle's edge up onto the pad
    pod = np.clip((POD_X / 2 + 25 - (s - POD_AT)) / 25, 0, 1) * RIDE
    throat = np.clip((THROAT_CLAMP[-1][0] + EAR + 25 - np.abs(s - neck.girth / 2)) / 25, 0, 1) * THROAT_RIDE
    return np.where(s < GAP / 2, pad, np.maximum(pod, throat))


def over_neck(neck):
    """X and Z on the neck, from the strap's top face at the ridge, of a point drawn flat."""
    def curve(x, z):
        x, z, _, _ = neck.at(x, STRAP_T + rise(neck, x) + z)
        return x, z - neck.b - STRAP_T - PAD[2]
    return curve


def cable_line(girth):
    x = np.linspace(-GAP / 2 - REACH, GAP / 2 + REACH, 121)
    return np.c_[x, np.full(len(x), CABLE_Y), BORE_Z - dip(x, girth)]


def cable_fitted(neck):
    """The cable's centre line over a neck, from pod edge to pod edge."""
    return fit(cable_line(neck.girth), over_neck(neck))


def cable_shown(neck):
    return float(np.linalg.norm(np.diff(cable_fitted(neck), axis=0), axis=1).sum())


def nape_contents(girth=1070):
    """The cable from pod edge to pod edge and the coax from the joint to the tracker pod's edge."""
    p = lead_line()
    x = np.arange(p[-1, 0] + 2, GAP / 2 + REACH, 2.0)
    p = np.r_[p, np.c_[x, np.full(len(x), p[-1, 1])]]
    t = np.clip((p[:, 1] - CAP_Y[1]) / (p[-1, 1] - CAP_Y[1]), 0, 1)
    z = COAX / 2 + 0.05 + (COAX_AT[1] - COAX / 2 - 0.05) * t * t * (3 - 2 * t)
    return {"patch": box(0, PATCH_Y, BACK - 0.01, *PATCH), "joint": box(0, JOINT_Y, 0.1, *JOINT),
            "cable": pipe(cable_line(girth), CABLE), "coax": pipe(np.c_[p, z - np.where(t == 1, dip(p[:, 0], girth), 0)], COAX)}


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
        s = POD_AT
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
    cap, br, bought = P["PatchCap"], P["Bridge"], nape_contents()
    for r in NAPES:
        soft = {k: on_nape(v, ridge(r)) for k, v in {"bridge": settle(br, 1070), "cable": bought["cable"], "coax": bought["coax"]}.items()}
        solids = {"cap": cap, "patch": bought["patch"], "joint": bought["joint"], **soft}
        h = clashes(solids)
        ok(f"nothing overlaps on a {r - STRAP_T:.0f} ridge", not h, h or f"{len(solids) * (len(solids) - 1) // 2} pairs")
        under = (add([cap, soft["bridge"]]) ^ strap_over(r - 0.2) ^ box(0, 0, -200, 400, 44, 400)).volume()
        ok("     cap and bridge stay on top of the strap", under < 1, f"{under:.2f} mm3 inside it")
        held = [(soft["bridge"] ^ cap.translate(d)).volume() for d in ((0, 0, 1.5), (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0))]
        ok("     bridge blocks the cap lifting 1.5 or sliding 1 mm any way", min(held) > 20, ", ".join(f"{v:.0f}" for v in held) + " mm3 in the way")
    ok("cap goes into its window from below", all((cap.translate((0, 0, -z)) ^ br).volume() < 1e-2 for z in range(0, 13)))
    gap = cap.min_gap(bought["patch"].translate((0, 0, -0.5)), 5)
    face = BACK + PATCH[2]
    ok("patch has room at its sides", gap >= FIT - 0.01, f"{gap:.2f} mm, {AIR} mm of air on its face, {ROOF} mm of plastic over that")
    metal = max(bought["joint"].bounding_box()[5], *(cable_fitted(n)[:, 2].max() + CABLE / 2 for n in necks.values()))      # the coax tucks under the cable
    ok("no lead rises above the patch face on any neck", metal < face, f"highest {metal:.1f}, patch face {face:.1f}")
    b = cap.bounding_box()
    ok("cap is no more than 13 mm above the strap and 32 along it", b[5] <= 13 and b[3] - b[0] <= 32, f"{b[5]:.1f} high, {b[3] - b[0]:.1f} along, {b[1]:.1f} to {b[4]:.1f} across; strap edges at 22.0 to 25.4")
    near = (box(0, 0, 0, 200, 200, 40) - cap_outside()).min_gap(cap_outside() ^ (box(0, PATCH_Y, 0, 2 * CUP[0], 2 * CUP[1], BACK + PATCH[2]) + box(0, PATCH_Y, 0, PATCH[0] - 2, PATCH[1] - 2, CAP_H - ROOF)), 9)
    ok("cap walls", near >= WALL - 0.01, f"{near:.2f} mm")

    print("Bridge")
    thin = (grow(bore, WALL) - hump - CS.square((SLIT + 2.6, 9), True)).area()
    ok("tube walls", thin < 1e-3 and COAX_AT[1] - COAX_R >= WALL - 1e-6, f"{SKIN} over, {FLOOR} under")
    over = min((br ^ box(x, y, 0, .2, .2, 40)).bounding_box()[5] - LEAD[1] for x, y in lead_line() if y > CAP_Y[1] + 4)
    ok("plastic over the coax between cap and tube", over >= WALL, f"{over:.2f} mm")
    skin = min((br ^ along(CS.square((.1, 40)).translate((y, 0)), -10, 10)).volume() / 2 for y in np.arange(CAP_Y[0] - FLANGE + .2, CAP_Y[0] - 1, .5))
    ok("sheet over the cap's flange", skin / 2 ** 0.5 >= WALL, f"{skin / 2 ** .5:.2f} mm thick")
    worst = (BRIDGE_H + STRAP_T / 2) / (52 + STRAP_T / 2)
    ok("outer skin stretches 25% or less on a radius of 52", worst <= 0.25, f"{worst:.0%}")
    for name, n in necks.items():
        d = np.diff(cable_fitted(n), axis=0)
        long = np.linalg.norm(d, axis=1)
        turn = np.arccos(np.clip((d[1:] * d[:-1]).sum(1) / long[1:] / long[:-1], -1, 1))
        bend = 1 / np.convolve(turn / long[1:], np.ones(9) / 9, "valid").max()                  # over about one cable diameter
        ok(f"{name} neck: cable bends at 4 diameters or more", bend / CABLE >= 4, f"{bend / CABLE:.1f}, and {long.sum():.0f} mm shows from pod to pod")
    move = [abs(float(dip(GAP / 2, n.girth))) for n in necks.values()]
    ok("tube is pushed 2 mm or less to meet the grooves", max(move) <= 2, ", ".join(f"{v:.1f}" for v in move) + " mm")
    flat = (br ^ add(box(sx * (GAP / 2 + 20), 0, 0, 40, 200, 30) for sx in (-1, 1))).volume()
    ok("bridge fits between the pods with the strap flat", flat < 1e-3, f"{flat:.1f} mm3 too long")
    mid = br.slice(SHEET / 2)
    ring = [(dot(sx * x, y, SEW_D / 2 + 1.2) - dot(sx * x, y, SEW_D / 2), dot(sx * x, y, SEW_D / 2 - .1)) for sx, x, y in product((-1, 1), SEW_X, SEW_Y)]
    good = sum((r - mid).area() < 1e-3 and (h ^ mid).area() < 1e-3 for r, h in ring)
    ok("every stitch hole is open, ringed by sheet and over a 44 strap", good == len(ring) and max(SEW_Y) <= 20.6, f"{good} of {len(ring)}")
    b = br.bounding_box()
    print(f"     bridge {b[3] - b[0]:.0f} along the strap x {b[4] - b[1]:.0f} x {b[5]:.1f} high, {2 * len(SEW_X) * len(SEW_Y)} stitch holes")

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
