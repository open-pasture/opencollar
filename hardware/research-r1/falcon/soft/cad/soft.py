"""Falcon's soft parts: a TPU bridge locked under the clamp screws, a TPU shoe under each pod, and the hard plate in each shoe.

Drawn to the middle neck, printed standing on edge, so every layer runs along the strap. They are drawn solid. The slicer
makes them soft: two walls and a light gyroid fill, sealed all round. FILL sets the softness.
"""
import here  # noqa: F401
from itertools import combinations
import numpy as np
import spec
spec.RIDE = 5.0                                   # 3.0 plate and 2.0 of TPU. It was a 3.0 PETG saddle
import balance as bal, pods, strapkit as kit, assembly
kit.RIDE = assembly.RIDE = spec.RIDE
from shape import CS, M, add, box, dot, ex, grow, mesh, pin, rr, screw
from spec import CABLE, CLAMP, CLAMP_SCREW, POD_AT, STRAP_BUY, STRAP_T, STRAP_Y, TAIL

RIDE = spec.RIDE
FILL = 12                                         # percent gyroid inside the soft parts, with two walls. The test squares pick it
CHANNEL = (24.0, 3.4)                             # over the ridge: width along the strap, and height off the hide
SWAY = 12.5                                       # the wire's pocket: how far it can swing in toward the strap at the ridge
RIDGE = 5.0                                       # pad thickness on the ridge, as the neoprene had
ROOM, COVER = 0.5, 2.0                            # over the strap in its sleeve; the sleeve's top
LOOP = 15.0                                       # half length of the loop over the strap: it stops before the tracker's nose
SLOT_Y, WALL_Y = STRAP_BUY / 2 + .7, 3.0
CY = 40.6                                         # cable, from the strap's centre
R_BORE, WALL = CABLE / 2 + .25, 1.6
CUFF = (4.65 + .25, 1.6)                          # bore radius over the boot's tail, and its wall
END, CUFF_END = -44.5, -39.5                      # pod frame X where the bridge and its cuffs stop
PLATE = (76.0, 68.8, 3.0)
TONGUE = (2.5, 1.4)                               # the plate's edge that the shoe hooks over
WING = (-43.0, 51.0)                              # the shoe's ends, pod frame X
SHOE_Y, EDGE = 34.4, 2.0                          # half length along the spine; rounding toward the hide

def poly(p):
    p = np.asarray(p, float); a = np.dot(p[:, 0], np.roll(p[:, 1], -1)) - np.dot(p[:, 1], np.roll(p[:, 0], -1))
    return CS([p if a > 0 else p[::-1]])

class Fit:
    """Sections in the plane across the neck, X and Z."""
    def __init__(s, girth):
        s.n = bal.Neck(girth)
        x, z, t, _ = (float(v) for v in s.n.at(POD_AT, RIDE + STRAP_T))
        s.o, s.t = np.array([x, z]), np.radians(t)
        u = np.linspace(0, 2 * np.pi, 1500, endpoint=False)
        s.hide = CS([np.c_[s.n.a * np.cos(u), s.n.b * np.sin(u)]])
        # The strap pulled tight: a straight line from each pod's plate to where it lands on the ridge pad.
        q = np.array([s.n.at(v, RIDGE)[:2] for v in np.linspace(-45, 45, 181)])
        e = s.w([[-PLATE[0] / 2, -STRAP_T]])[0]
        s.taut = CS.hull_points(np.r_[max(s.hide.to_polygons(), key=len), s.w([[q * PLATE[0] / 2, -STRAP_T] for q in (-1, 1)])])
        s.under = (poly(np.r_[q, [e], [[e[0], 0]], [[-e[0], 0]], [[-e[0], e[1]]]])).hull()
    def w(s, p):
        """Pod frame X, Z to the world."""
        p = np.asarray(p, float); c, k = np.cos(s.t), np.sin(s.t)
        return np.c_[p[:, 0] * c + p[:, 1] * k, -p[:, 0] * k + p[:, 1] * c] + s.o
    def local(s, cs):
        """World section to the pod frame."""
        return cs.translate(tuple(-s.o)).rotate(float(np.degrees(s.t)))
    def between(s, x):
        """World half planes: everything nearer the ridge than pod frame X = x, both sides."""
        a = poly(s.w([[x, -90], [x, 90], [x - 300, 90], [x - 300, -90]]))
        return a ^ a.mirror((1, 0))
    def cable(s, top=None, n=61):
        """Centre line, boot to boot: one smooth curve through the ridge."""
        x0 = -pods.POD_X / 2 - TAIL
        a, b = s.w([[x0, pods.lead_z(x0)], [x0 - 1, pods.lead_z(x0 - 1)]])
        d = (b - a) / np.linalg.norm(b - a)
        best = None
        for h in ([top] if top is not None else np.arange(8, 16.1, .5)):
            for k in np.arange(.7, 1.6, .1):
                c = np.array([0, s.n.b + h]); L = np.linalg.norm(a - c) * k
                t = np.linspace(0, 1, n)[:, None]
                p = (2*t**3 - 3*t**2 + 1) * a + (t**3 - 2*t**2 + t) * L * d + (-2*t**3 + 3*t**2) * c + (t**3 - t**2) * L * np.array([-1, 0])
                g = np.gradient(p, axis=0); gg = np.gradient(g, axis=0)
                r = 1 / (np.abs(g[:, 0]*gg[:, 1] - g[:, 1]*gg[:, 0]) / np.hypot(*g.T)**3).max()
                if best is None or r > best[0]: best = (float(r), float(h), p)
        r, h, p = best
        return r, h, np.r_[p, p[-2::-1] * [-1, 1]]

TAB = (-26.5, 33.6, 3.8)                          # the lock tabs: how far under the pod, half width, thickness. The gap beside the strap is 4.0
OFF = 2.0                                         # the closed side stays this far off the hide
F = Fit(1070)
HEIGHT_C = 11.5                                   # cable centre over the hide at the ridge
BEVEL = 2.4                                       # the plate's long edges slope out by this much, and the shoe hooks over them

def stack(section, y0, y1, hide, edge=EDGE):
    """Section along Y, its hide side rounded off at both ends."""
    out = [ex(section, y0 + edge, y1 - y0 - 2 * edge)]
    for i in range(int(edge / .2)):
        d = edge - np.sqrt(edge**2 - (edge - (i + .5) * .2)**2)
        s = section - grow(hide, d)
        out += [ex(s, y0 + i * .2, .2), ex(s, y1 - (i + 1) * .2, .2)]
    return add(out).rotate((90, 0, 0)).mirror((0, 1, 0))          # X, Z section; extruded along +Y

def ribbon(path, section):
    """Convex section, points (off, y) with off along the path's normal, swept along a world path."""
    d = np.gradient(path, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]
    nrm = np.c_[-d[:, 1], d[:, 0]]; nrm *= np.sign(nrm[len(nrm) // 2, 1])
    at = section if callable(section) else lambda i: section
    f = [np.array([[p[0] + o * m[0], y, p[1] + o * m[1]] for o, y in at(i)]) for i, (p, m) in enumerate(zip(path, nrm))]
    return add(M.hull_points(np.r_[a, b]) for a, b in zip(f, f[1:]))

def drop(r, slit=1.0, c=CY):
    """Round hole with a 45 degree roof toward +Y, so it needs no support."""
    a = np.linspace(-np.pi * 1.25, np.pi * .25, 32)
    return [(r * np.cos(v), c + r * np.sin(v)) for v in a] + [(slit / 2, c + r * 2**.5 - slit / 2), (-slit / 2, c + r * 2**.5 - slit / 2)]

def lane(path):
    """How far the pocket reaches in toward the strap along the wire: nothing at the boots, all of SWAY at the ridge."""
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    return SWAY * np.sin(np.pi * s / s[-1])**2

def wide(r, sway, slit=1.0):
    """The pocket's section: the round hole swept in by sway."""
    p = drop(r, slit) + drop(r, slit, CY - sway)
    return CS.hull_points(np.array(p)).to_polygons()[0]

WEB_FOOT = 24.0                                   # half length of the web that carries the wire tube
WEB_TOP, ROOT = 0.0, 1.5                          # near the pods the webs lie low, clear of the tracker's nose

def clear_nose(room=3.2):
    """Space to keep free round the tracker pod's nose, on both sides, so that the bridge has no wrong way round."""
    near = assembly.place(F.n, pods.SHELLS["tracker"]["TrackerShell"], POD_AT, RIDE + STRAP_T, 0).translate((0, -assembly.LINE_Y, 0))
    c = np.cos(F.t), np.sin(F.t); x, z = F.o
    nose = near ^ box(x - 38 * c[0] - 25, 0, 0, 50, 90, 600)
    nose = nose.hull().minkowski_sum(M.sphere(room, 16))
    return nose + nose.mirror((1, 0, 0))

def bridge():
    u, ends = F.under, F.between(END)
    top = grow(u, STRAP_T + ROOM + COVER)
    solid = lambda q: grow(grow(q, -1.4), 1.4)
    loop = CS.square((2 * LOOP, 600), True).translate((0, F.n.b))
    # channel over the ridge: the pads either side carry, the ridge itself is not touched
    gap = grow(F.hide, CHANNEL[1]) ^ CS.square((CHANNEL[0], 600), True).translate((0, F.n.b))
    gap = grow(grow(gap + F.hide, 1.6), -1.6)                     # and the pads' edges beside it are rounded
    low = solid((u - F.hide) ^ ends)
    body = low + (solid(top ^ loop) - F.hide)
    body = grow(grow(body, 1.5), -1.5) - gap
    body = grow(grow(body, -.7), .7)                              # breaks the pads' corners at the channel
    y0, y1 = -SLOT_Y - WALL_Y, SLOT_Y + WALL_Y
    s = stack(body, y0, y1, F.hide)
    free, tight_ = clear_nose(), clear_nose(2.6)
    # rails beside the strap, as high as the strap, that run on under the pods as tabs. The clamp screws go through them
    band = (grow(u, STRAP_T) - F.hide) ^ F.between(END + 1.5)
    rail = grow(grow(band - grow(F.hide, OFF), -.6), .6)
    side = stack(rail, -TAB[1], TAB[1], grow(F.hide, OFF))
    lift = add(ex(grow(u, STRAP_T + 1) - grow(u, .2 * i), SLOT_Y + .2 * i, .21) for i in range(int(STRAP_T / .2) + 1))          # on the wire's side the rail climbs at 45 degrees, so that it prints
    side -= lift.rotate((90, 0, 0)).mirror((0, 1, 0))
    s += side - ex(gap, -80, 160).rotate((90, 0, 0)) - free - box(0, 0, 0, 300, 2 * SLOT_Y, 900)
    for q in (-1, 1):
        flat = ex(rr(-END + TAB[0] + 4, TAB[1] - SLOT_Y, 2.0), -STRAP_T + .1, TAB[2])
        for a in (-1, 1):
            t = flat.translate(((END - 4 + TAB[0]) / 2, a * (SLOT_Y + TAB[1]) / 2, 0))
            keep = assembly.place(F.n, t, POD_AT, RIDE + STRAP_T, 0)
            keep = (keep if q > 0 else keep.mirror((1, 0, 0))) - tight_
            keep = keep.minkowski_difference(M.sphere(.6, 12)).minkowski_sum(M.sphere(.6, 12))     # no feather edge where the nose's room cuts it
            t -= pin(CLAMP[0][0], a * 30, -20, 3.6, 40)
            t -= box((TAB[0] - 1.2 - 43) / 2, a * (SLOT_Y + TAB[1]) / 2, -STRAP_T / 2 - .06, 43 + TAB[0] - 1.2, TAB[1] - SLOT_Y - 2.4, .12)   # a hairline inside: the slicer puts walls on both sides of it, so the tab prints solid
            t = assembly.place(F.n, t, POD_AT, RIDE + STRAP_T, 0).translate((0, 0, 0))
            s += (t if q > 0 else t.mirror((1, 0, 0))) ^ keep
    r, h, path = F.cable(HEIGHT_C); sway = lane(path)
    out = lambda i: wide(R_BORE + WALL, sway[i], 1.0 + 2 * WALL * .4)
    s += ribbon(path, out)
    mid = max(grow(u, -1.4).to_polygons(), key=len)
    over = max(grow(u, STRAP_T + ROOM + COVER - 1.0).to_polygons(), key=len)
    d = np.gradient(path, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]
    up = mid[mid[:, 1] > F.n.b * .6]; up = up[np.argsort(up[:, 0])]
    edge = np.linspace(-WEB_FOOT, WEB_FOOT, 121); edge = np.c_[edge, np.interp(edge, up[:, 0], up[:, 1])]    # the web's foot on the pad, shared out evenly along the wire
    es = np.r_[0, np.cumsum(np.linalg.norm(np.diff(edge, axis=0), axis=1))]; ps = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    way = 1 if path[-1][0] > path[0][0] else -1
    root = np.c_[[np.interp(ps / ps[-1] * es[-1] if way > 0 else es[-1] * (1 - ps / ps[-1]), es, edge[:, k]) for k in (0, 1)]].T
    f, ramp = [], []
    for i, (p, t) in enumerate(zip(path, d)):                     # webs from the pad out to the tube, 45 degrees or steeper
        n = np.array([-t[1], t[0]]) * (1 if t[0] > 0 else -1)
        near = lambda c: c[np.argmin(np.abs((c - p) @ t) + 1e3 * (np.linalg.norm(c - p, axis=1) > 14))]
        q = root[i]
        top_o = (R_BORE + WALL) * float(np.interp(abs(p[0]), (12, 26), (1, WEB_TOP)))
        sec = [[p[0] + o * n[0], y, p[1] + o * n[1]] for o, y in out(i) if y < CY + 2 and o <= top_o + .01]
        f.append(np.array(sec + [[q[0] + o * n[0], SLOT_Y + 1.2, q[1] + o * n[1]] for o in (-1.0 - ROOT * float(np.interp(abs(p[0]), (12, 26), (0, 1))), 1.0 - ROOT * float(np.interp(abs(p[0]), (12, 26), (0, 1))))]))
        if abs(p[0]) < LOOP - .8:
            q = near(over); ramp.append(np.array(sec + [[q[0] + o * n[0], SLOT_Y - 5.5, q[1] + o * n[1]] for o in (-.3, .3)]))
    s += (add(M.hull_points(np.r_[a, b]) for a, b in zip(f, f[1:]))) - clear_nose()
    s += add(M.hull_points(np.r_[a, b]) for a, b in zip(ramp, ramp[1:]))
    lip = grow(F.hide, OFF).to_polygons(); lip = max(lip, key=len); lip = np.r_[lip, lip[:1]]
    ls = np.r_[0, np.cumsum(np.linalg.norm(np.diff(lip, axis=0), axis=1))]; lu = np.arange(0, ls[-1], .02)
    lip = np.c_[np.interp(lu, ls, lip[:, 0]), np.interp(lu, ls, lip[:, 1])]; lip = lip[lip[:, 1] > 0]
    ends_ = F.between(END) ^ (grow(F.hide, 60) - grow(F.hide, OFF))
    ends_ = grow(grow(ends_, -5), 5)                              # its lower corners are round, so they cannot dig in
    skirt = []
    for i, (p, t) in enumerate(zip(path, d)):                     # from the wire's tube down to just off the hide, with a sloped outside
        n = np.array([-t[1], t[0]]) * (1 if t[0] > 0 else -1)
        q = lip[np.argmin(np.abs((lip - p) @ t) + 1e3 * (np.linalg.norm(lip - p, axis=1) > 40))]
        o_ = float((q - p) @ n)
        sec = [[p[0] + o * n[0], y, p[1] + o * n[1]] for o, y in out(i) if o < 2.5]
        skirt.append(np.array(sec + [[p[0] + o_ * n[0], y, p[1] + o_ * n[1]] for y in (SLOT_Y + .5, CY + 1.0)] + [[p[0] + (o_ + 2) * n[0], CY + 3.6, p[1] + (o_ + 2) * n[1]]]))
    sk = add(M.hull_points(np.r_[a, b]) for a, b in zip(skirt, skirt[1:])) ^ ex(ends_, -80, 160).rotate((90, 0, 0))
    s += sk - clear_nose() - ex(grow(u, STRAP_T + ROOM + COVER) , -80, 80 + SLOT_Y).rotate((90, 0, 0)).mirror((0, 1, 0))
    cx = np.linspace(-pods.POD_X / 2 - TAIL - 1.5, CUFF_END, 8)
    cuff = F.w(np.c_[cx, [pods.lead_z(v) for v in cx]])
    cb = np.linspace(-pods.POD_X / 2 - TAIL - .4, CUFF_END + 2, 8); hole = F.w(np.c_[cb, [pods.lead_z(v) for v in cb]])
    sides = (lambda p: p, lambda p: (p * [-1, 1])[::-1])
    rc = sum(CUFF); n_ = 8
    for q in sides:                                               # cuffs, cut back at 45 degrees on the strap side so that they print unsupported
        e = q(cuff); e = e if np.linalg.norm(e[0] - F.w([[-40, 5]])[0] * (1 if q is sides[0] else np.array([-1, 1]))) > np.linalg.norm(e[-1] - F.w([[-40, 5]])[0] * (1 if q is sides[0] else np.array([-1, 1]))) else e[::-1]
        run = np.linalg.norm(e - e[0], axis=1); c = ribbon(e, drop(rc, 2.6))
        d1 = (e[-1] - e[0]) / run[-1]; m1 = np.array([-d1[1], d1[0]])
        P = lambda a, y, o: [*(e[0] + d1 * a + m1 * o), y]
        cut = [P(a, y, o) for o in (-9, 9) for a, y in ((2.5, CY - rc - .2), (12, CY - rc + 9.3), (12, CY - rc - .2))]
        s += c - M.hull_points(np.array([[p[0], p[2], p[1]] for p in cut]))
    slit = [(0, CY - .6), (0, CY + .6), (-19, CY + .6 - .82 * 19), (-19, CY - .6 - .82 * 19)]          # it opens underneath, against the hide, and slants so that it prints and holds the wire in
    s -= ribbon(path, lambda i: wide(R_BORE, sway[i])) + ribbon(path, slit)
    for q in sides: s -= ribbon(q(hole), drop(CUFF[0])) + ribbon(q(hole), slit)
    room = (grow(u, STRAP_T + ROOM) - u) ^ F.between(END + 30)
    s -= ex(room, -SLOT_Y, 2 * SLOT_Y).rotate((90, 0, 0)).mirror((0, 1, 0))
    s -= ex(gap, -80, 160).rotate((90, 0, 0)) + ex(F.hide, -80, 160).rotate((90, 0, 0))
    bits = sorted(s.decompose(), key=lambda q: -q.volume())
    assert all(q.volume() < 5 for q in bits[1:]), [round(q.volume(), 1) for q in bits]
    return bits[0], (r, h, path, body)

def wedge(gap=0.0):
    x, t = PLATE[0] / 2 + gap, PLATE[2]
    top = [(-x, -STRAP_T + 50), (x, -STRAP_T + 50)] if gap else [(-x, -4.6), (2.2 - x, -STRAP_T), (x - 2.2, -STRAP_T)]
    return poly(top + [(x, -STRAP_T - t + BEVEL), (x + BEVEL, -STRAP_T - t), (-x - BEVEL, -STRAP_T - t), (-x, -STRAP_T - t + BEVEL)])

RIB = (22.0, 37.0, 2.0, 3.0, 26.0)                # the plate's two stiff bars: from and to X, TPU left under them there, half length
WINDOW = (33.0, 55.0, 5.0)                        # opening in the plate's middle, and its corners. The shoe fills it

def bars(gap=0.0):
    """The two ribs. They grow deeper as the neck curves away, and their ends slope so that the shoe's pockets print."""
    x0, x1, t0, t1, y = RIB; z = -STRAP_T - PLATE[2]
    xs = np.linspace(x0 - gap, x1 + gap, 14)
    low = [(x, min(z, -(F.n.gap(POD_AT, x) + RIDE + STRAP_T) + 1.12 * np.interp(x, (x0, x1), (t0, t1))) - gap) for x in xs]
    q = poly([(xs[0], z + .1), *low, (xs[-1], z + .1)]); q = q + q.mirror((1, 0))
    y += gap
    ends = poly([(-y, z + .2), (y, z + .2), (y - 9, z - 8.8), (9 - y, z - 8.8)]).extrude(200).rotate((90, 0, 90)).translate((-100, 0, 0))
    return ex(q, -y, 2 * y).rotate((90, 0, 0)) ^ ends

def plate():
    """The hard half of the old saddle: a frame. Two bars carry the four screws, and sloping edges hold the shoe. Pod frame about the strap."""
    x, y, t = PLATE
    s = ex(wedge(), -y / 2, y).rotate((90, 0, 0)) ^ ex(rr(x + 2 * BEVEL, y, 4.4), -40, 60)
    s += bars()
    s -= ex(rr(*WINDOW), -40, 60)
    for a, b in CLAMP: s -= pin(a, b, -40, 3.4, 60)
    return s

def shoe():
    hide = F.local(F.hide)
    x0, x1 = WING
    low = lambda x: -(F.n.gap(POD_AT, x) + RIDE + STRAP_T)
    top = [(x0, low(x0) + 3.0), (-41.6, -STRAP_T - .1), (41.6, -STRAP_T - .1), (47, -8.2), (x1, low(x1) + 2.0), (x1, -60), (x0, -60)]
    whole = grow(grow(poly(top) - hide, -.9), .9)
    blunt = poly([(38, -STRAP_T - .1), (41.6, -STRAP_T - .1), (x1, low(x1) + 5.0), (x1, -60), (38, -60)]) - hide
    blunt -= poly([(x1 - 9, low(x1 - 9) - .01), (x1 - 4, low(x1 - 4) + .35), (x1 + 1, low(x1 + 1) + 1.8), (x1 + 1, -70), (x1 - 9, -70)])   # and it lifts off the hide
    blunt = grow(grow(blunt, -2.0), 2.0)
    whole = (whole ^ CS.square((41 - x0 + 5, 400)).translate((x0 - 5, -200))) + (blunt ^ CS.square((60, 400)).translate((41, -200)))
    tight = F.taut + F.taut.mirror((1, 0)) + F.under
    s = stack(whole - wedge(.15), -SHOE_Y, SHOE_Y, hide) - bars(.15)
    # a cushion fills the plate's window, up to the strap. Its two ends slope so that it prints without support
    a, b, r = WINDOW; z = -STRAP_T - .1
    t = PLATE[2] + .4
    s += (ex(rr(a - .4, b - .4, r), z - t, .1) + ex(rr(a - .4, b - .4 - 2 * t, r), z - .1, .1)).hull()
    out = CS.square((400, 400), True)                             # the strap's own path is cut from the lip, easing back to full at 45 degrees
    cut = [ex(out - F.local(grow(tight, -.1)), -SLOT_Y - .3, 2 * SLOT_Y + .6)] + [
        ex(out - F.local(grow(tight, -.1 + .2 * i)), SLOT_Y + .3 + .2 * (i - 1), .21) for i in range(1, 20)]
    s -= add(cut).rotate((90, 0, 0)).mirror((0, 1, 0))
    for a, b in CLAMP: s -= pin(a, b, -40, 6.6, 40 - STRAP_T - 1)
    c = 9.0                                                       # its two outer corners are cut back at 45 degrees, so that it still prints on edge
    plan = CS([np.array([(-60, -SHOE_Y), (x1 - c, -SHOE_Y), (x1, -SHOE_Y + c), (x1, SHOE_Y - c), (x1 - c, SHOE_Y), (-60, SHOE_Y)])])
    s = s ^ ex(grow(grow(plan, -3), 3), -60, 80)
    return s, (whole - wedge(.15), None)
