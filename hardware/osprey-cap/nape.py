"""Osprey's nape cap: a hard cap for the second antenna, the soft bridge with a window for it, and the tracker's boot with a second lead.

From Pannier 14C, for the Quectel antenna and the R1 platform. Drawn like platform/cad/strapkit.py: on a flat strap whose top
face is Z = 0, X along the strap toward the tracker pod, Y along the spine toward the cable, the ridge at X = 0.
The cap goes in from below through the bridge's window. Its flange is trapped between the bridge and the strap.
Import this first: it finds the platform and changes its modules in memory only. No file of research-r1 is written.
"""
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
R1 = Path(os.environ.get("R1", HERE.parents[2] / "OpenCollar/hardware/research-r1"))
os.environ["R1_COLLAR"] = str(HERE / "collar.py")
sys.path[:0] = [str(HERE), str(R1 / "platform/cad")]

import loadout
import pods
from shape import CS, M, add, bed, box, dot, ex, np, rr

ANT, COAX, COAX_AT = (getattr(loadout._mod, k) for k in ("ANT", "COAX", "COAX_AT"))

ROOF, AIR, BACK = 1.6, 0.6, 0.8   # over the antenna, clear gap on its face for the solder bump, pressed-in rubber tape behind it
FIT, SIDE = 0.3, 1.25             # round the antenna, cap walls
CAP_H = BACK + ANT[2] + AIR + ROOF
CUP = ANT[0] / 2 + FIT            # half size of the cavity
CAP = CUP + SIDE                  # half size of the cap
MID = 3.0                         # its middle from the strap's, toward the cable: the lead is only just long enough
FLANGE, LIP = 3.5, 1.4            # flange past the cap on both Y sides: width, edge. 45 degrees above, so it prints
CAP_EDGE = 1.5
WINDOW = 0.3                      # round the cap
COLLAR_H, COLLAR_X = 6.6, 19.5    # slope round the cap that sheds rubbing, and its foot along the strap
WEB_H = 5.0                       # between the cap and the tube, over the lead
LEAD, LEAD_R, LEAD_A = (COAX + .75, 3.5), 7.0, 45.0      # groove: width, depth; the lead's bends, and its slope between them
STIFF = (CAP + 1, 22.0)           # the bridge is flat along the cap and follows the strap from here on


def _kit():
    import strapkit
    return strapkit


def strap_over(r):
    """Everything below the strap's top face on a ridge."""
    return M.cylinder(200, r, quality=512).translate((0, 0, -100)).rotate((90, 0, 0)).translate((0, 0, -r))


def cap_section(room=0.0):
    """Y, Z outline of the cap with its flanges."""
    y, up = CAP + room, room * (2 ** .5 - 1)
    half = [(y + FLANGE, -4), (y + FLANGE, LIP + up), (y, LIP + FLANGE + up), (y, CAP_H - CAP_EDGE), (y - CAP_EDGE, CAP_H)]
    return _kit().poly([(MID + a, b) for a, b in half] + [(MID - a, b) for a, b in half[::-1]])


def cap_outside():
    k = _kit()
    ends = [(-CAP, -4), (CAP, -4), (CAP, CAP_H - CAP_EDGE), (CAP - CAP_EDGE, CAP_H), (CAP_EDGE - CAP, CAP_H), (-CAP, CAP_H - CAP_EDGE)]
    return k.along(cap_section(), -CAP, CAP) ^ k.across(ends, -90, 90)


def lead_line():
    """The lead from the middle of the antenna's edge to its place beside the cable. X, Y."""
    r, a, y0, y1 = LEAD_R, np.radians(LEAD_A), MID + CAP + .3, _kit().CABLE_Y + COAX_AT[0]
    u, w, run = np.linspace(0, a, 8), np.linspace(a, np.pi / 2, 8), (y1 - y0 - r) / np.cos(a)
    one = np.c_[r - r * np.cos(u), y0 + r * np.sin(u)]
    two = one[-1] + run * np.array([np.sin(a), np.cos(a)]) + np.c_[r * (np.cos(a) - np.cos(w)), r * (np.sin(w) - np.sin(a))]
    return np.r_[[(0, MID + (ANT[1] + COAX) / 2 + .02)], one, two]


def lead_groove(both=True):
    """Open toward the strap. The bridge has it to both sides, so it has no wrong way round."""
    p = lead_line()
    p = np.r_[[(0, p[0, 1] - 1)], p, [(p[-1, 0] + 6, p[-1, 1])]]
    g = ex(add((dot(*a, LEAD[0] / 2) + dot(*b, LEAD[0] / 2)).hull() for a, b in zip(p, p[1:])), -5, 5 + LEAD[1])
    return g + g.mirror((1, 0, 0)) if both else g


def cap():
    """All of it opens toward the strap, so it prints roof down with nothing to hold up."""
    s = cap_outside() - strap_over(_kit().NAPES[1])               # the foot follows the flattest ridge
    s -= box(0, MID, -5, 2 * CUP, 2 * CUP, 5 + BACK + ANT[2])
    s -= box(0, MID, 0, ANT[0] - 2, ANT[1] - 2, CAP_H - ROOF)    # the antenna rests on a 1 mm ledge
    return s - add(box(0, MID + sy * CAP, -5, LEAD[0] + .4, 2 * FLANGE + 4, 5 + LEAD[1]) for sy in (-1, 1))                       # a way out on both sides: the cap fits either way round


def tube():
    """Bore and outside of the cable's tube, with the lead tucked under the cable's side."""
    k = _kit()
    at = (COAX_AT[0], k.BORE_Z + COAX_AT[1])
    b = (dot(0, k.BORE_Z, k.BORE_R) + dot(*at, COAX / 2 + k.LEAD_GAP)).hull()
    foot = k.poly([(k.HUMP_FOOT[0], 0), (k.HUMP_FOOT[1], 0), (0, 1)])
    h = (dot(0, k.BORE_Z, k.BORE_R + k.SKIN) + dot(*at, COAX / 2 + k.LEAD_GAP + k.SKIN) + foot).hull() ^ CS.square((40, 40)).translate((-20, 0))
    return b, h


def bridge():
    """The platform's bridge with 14C's window. One TPU piece, prints floor down as drawn."""
    k, e = _kit(), COLLAR_X
    bore, hump = tube()
    y1 = k.CABLE_Y + k.HUMP_FOOT[0] + 1
    plan = rr(2 * k.SHEET_X, k.RAIL[1] - k.RAIL[0], 4).translate((0, sum(k.RAIL) / 2)) + CS.square((2 * e, y1)).translate((-e, 0))
    hole = rr(k.LOOP_X[1] - k.LOOP_X[0], 2 * k.LOOP_Y, 1.5)
    plan -= hole.translate((sum(k.LOOP_X) / 2, 0)) + hole.translate((-sum(k.LOOP_X) / 2, 0))
    lip = CAP + FLANGE + LIP + 2.6                               # the slope's Y + Z
    ring = [(MID - lip, 0), (MID + COLLAR_H - lip, COLLAR_H), (MID + lip - COLLAR_H, COLLAR_H), (MID + lip, 0)]
    far = [(-e, 0), (e, 0), (e, k.SHEET), (CAP + SIDE, COLLAR_H), (-CAP - SIDE, COLLAR_H), (-e, k.SHEET)]
    up = WEB_H - k.SHEET
    web = k.across([(-e, 0), (e, 0), (e, k.SHEET), (e - up, WEB_H), (up - e, WEB_H), (-e, k.SHEET)], MID + lip - WEB_H - 1, y1 + 1)
    s = ex(plan, 0, k.SHEET) + web + (k.along(k.poly(ring), -40, 40) ^ k.across(far, -90, 90)) + k.along(hump.translate((k.CABLE_Y, 0)), -k.TUBE_X, k.TUBE_X)
    s -= k.along(cap_section(WINDOW), -CAP - WINDOW, CAP + WINDOW) + lead_groove()
    s -= k.along((bore + CS.square((k.SLIT, 2)).translate((-k.SLIT / 2, -.5))).translate((k.CABLE_Y, 0)), -90, 90)
    for x in np.arange(-4, 5) * k.SLOT_PITCH:                    # the platform's cuts: beside the web the near side ties the tube on
        a = k.CABLE_Y + (k.HUMP_FOOT[0] - 1 if abs(x) > e + 1 else -1)
        s -= box(x, (a + k.CABLE_Y + 9) / 2, -1, k.SLOT, k.CABLE_Y + 9 - a, 1 + k.SLOT_H)
    return s


def boot():
    """The common boot with a second, smaller hole beside the cable's. Only the tracker pod gets it. The base is not changed."""
    p, edge = "tracker", -pods.POD_X / 2
    end = edge + pods.RING + .1 + pods.FLANGE_T
    s = pods.PARTS["Boot"][0]
    s += swept(dot(*COAX_AT, COAX / 2 + 1.2), edge - pods.TAIL, edge - .05) - swept(pods.lead(), edge - pods.TAIL - 5, edge + 1)
    hole = lambda room, neck: dot(*COAX_AT, COAX / 2 + room) + dot(COAX_AT[0] * .8, COAX_AT[1] * .8, neck)
    slit = CS.square((.6, 20)).translate((-.3, -20))
    s -= swept(hole(.15, .6), edge - pods.TAIL - 5, edge - .3) + swept(hole(.02, .35), edge - .31, end + .01) + swept(slit, edge - pods.TAIL - 5, edge - .3)
    return s ^ box(edge - pods.TAIL + 50, 0, -20, 100, 200, 60)


def swept(section, x0, x1):
    return pods.swept("tracker", section, x0, x1)


import strapkit as kit                                            # noqa: E402  its Bridge comes from collar.py's reshape, above
import assembly                                                   # noqa: E402
from spec import PAD, STRAP_T                                     # noqa: E402

CAP_PART, BOOT_PART = cap(), boot()
NEW = {"NapeCap": (CAP_PART, 1, True), "BootTwoLeads": (BOOT_PART, 1, pods.stand)}


def fit(p, curve):
    """The cap is rigid, so the bridge stays flat round it and then runs down to the strap. The tube follows the neck all the way."""
    w = np.clip((np.abs(p[:, 0]) - STIFF[0]) / (STIFF[1] - STIFF[0]), 0, 1)
    y0, y1 = MID + CAP + FLANGE, kit.CABLE_Y + kit.HUMP_FOOT[0]
    w = np.maximum(w * w * (3 - 2 * w), np.clip((p[:, 1] - y0) / (y1 - y0), 0, 1))
    x, z = curve(p[:, 0], p[:, 2])
    return np.c_[(1 - w) * p[:, 0] + w * x, p[:, 1], (1 - w) * p[:, 2] + w * z]


def antenna():
    return box(0, MID, BACK - .01, *ANT)


def lead_points(neck):
    """The lead from the antenna to the tracker's boot, on the flat strap."""
    p, end = lead_line(), kit.pod_end(neck)[0] - .7      # where the boot's own piece of it begins
    x = np.arange(p[-1, 0] + 2, end, 2.0)
    p = np.r_[p, np.c_[np.r_[x, end], np.full(len(x) + 1, p[-1, 1])]]
    p = np.r_[[p[0] + t * (p[1] - p[0]) for t in np.linspace(0, 1, 9)[:-1]], p[1:]]
    t = np.clip((p[:, 1] - MID - CAP) / (p[-1, 1] - MID - CAP), 0, 1)
    low, high = BACK + COAX / 2, kit.BORE_Z + COAX_AT[1]
    return np.c_[p, low + (high - low) * t * t * (3 - 2 * t) + (kit.cable_height(p[:, 0], neck) - kit.BORE_Z) * np.clip((p[:, 1] - kit.CABLE_Y - kit.HUMP_FOOT[0] + 2) / 2, 0, 1)]     # as kit.settle moves the bridge


def lead_fitted(neck):
    q = lead_points(neck)
    fine = np.concatenate([np.linspace(a, b, 6)[:-1] for a, b in zip(q, q[1:])] + [q[-1:]])
    return fit(fine, kit.over_neck(neck))


def on_top(neck, s):
    """Rigid, on the strap at the ridge."""
    return assembly.place(neck, s.translate((0, assembly.LINE_Y, 0)), 0, STRAP_T + PAD[2])


_collar = assembly.collar


def collar(girth=1070, bought=True):
    n = kit.bal.Neck(girth)
    out = _collar(girth, bought) + [("NapeCap", on_top(n, CAP_PART))]
    if bought:
        lead = kit.pipe(lead_fitted(n), COAX).translate((0, assembly.LINE_Y, n.b + STRAP_T + PAD[2]))
        out += [("second GNSS patch", on_top(n, antenna())), ("outside lead", lead)]
    return out


kit.fit, assembly.collar = fit, collar
pods.SHELLS["tracker"]["BootTracker"] = BOOT_PART
