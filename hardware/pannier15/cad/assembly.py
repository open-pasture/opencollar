"""Pannier 15A put together on a model neck, for verify.py and render.py. Millimetres.

World: X across the neck toward the tracker side, Y along the spine, Z up. The
neck is balance.Neck, a smooth ellipse. Rigid parts sit on the hide's tangent;
the strap and the TPU bridge follow the curve.
"""
import numpy as np

import balance as bal
import pods
import strapkit as kit
from shape import CS, add, box
from spec import PAD, PAD_SLIT, POD_AT, RIDE, STRAP_BUY, STRAP_T, STRAP_Y

LINE_Y = STRAP_Y["tracker"]                      # the strap's centre line in the world
POD_TURN = {"tracker": (1, 0), "battery": (-1, 180)}


def place(neck, s, at, height, turn=0):
    """Rigid part to the neck: its Z = 0 sits height off the hide at strap position at."""
    x, z, tilt, _ = neck.at(at, height)
    return s.rotate((0, 0, turn)).rotate((0, float(tilt), 0)).translate((float(x), 0, float(z)))


def wrap(neck, s, step=3.0):
    """The strap, drawn flat, laid round the neck."""
    def bend(p):
        x, z = kit.over_neck(neck)(p[:, 0], p[:, 2])
        return np.c_[x, p[:, 1], z + neck.b + STRAP_T + PAD[2]]
    return s.refine_to_length(step).warp_batch(bend)


def over_nape(neck, s):
    """Bridge or cable, drawn flat, laid over the ridge."""
    return kit.on_nape(s, kit.over_neck(neck)).translate((0, LINE_Y, neck.b + STRAP_T + PAD[2]))


def neoprene(neck):
    """Under the strap at the ridge, its underside on the hide. The strap comes down through a slit near each
    end, so the last few millimetres lie over the strap."""
    def bend(p):
        x, z, _, _ = neck.at(p[:, 0], 0.05 + p[:, 2] * (kit.rise(neck, p[:, 0]) - 0.1))
        return np.c_[x, p[:, 1], z]
    def over(p):
        x, z, _, _ = neck.at(p[:, 0], kit.rise(neck, p[:, 0]) + STRAP_T + .05 + p[:, 2])
        return np.c_[x, p[:, 1], z]
    under = box(0, LINE_Y, 0, 2 * PAD_SLIT, PAD[1], 1).refine_to_length(2.0).warp_batch(bend)
    end = PAD[0] / 2 - PAD_SLIT
    return under + add(box(sx * (PAD_SLIT + end / 2), LINE_Y, 0, end, PAD[1], PAD[2]).refine_to_length(2.0).warp_batch(over) for sx in (-1, 1))


def collar(girth=1070, bought=True):
    """[(name, solid)] for the whole collar on a neck of this girth."""
    n, line = bal.Neck(girth), lambda s: s.translate((0, LINE_Y, 0))
    P = {k: v[0] for k, v in kit.PARTS.items()}
    # Two halves: a warp cannot close a ring on itself.
    out = [("strap", wrap(n, line(box(sx * girth / 4, 0, -STRAP_T, girth / 2, STRAP_BUY, STRAP_T)))) for sx in (-1, 1)]
    for p, (side, turn) in POD_TURN.items():
        at = side * POD_AT
        out += [(k, place(n, s, at, RIDE + STRAP_T, turn)) for k, s in pods.SHELLS[p].items()]
        out.append(("PodSaddle", place(n, P["PodSaddle"].translate((0, STRAP_Y[p], 0)), at, RIDE + STRAP_T, turn)))
        out += [(k, place(n, s, at, RIDE + STRAP_T, turn)) for k, s in pods.contents(p).items() if k != "spare" and (bought or k == "panel")]
    bridge = over_nape(n, kit.settle(P["Bridge"], n))
    out.append(("neoprene", neoprene(n) - bridge))                # the loops' bars sink into the pad
    out.append(("Bridge", bridge))
    if bought:
        out += [(k, over_nape(n, s)) for k, s in kit.nape_contents(n).items()]
    low = girth / 2
    out += [(k, place(n, line(s), low, kit.THROAT_RIDE + STRAP_T)) for k, s in
            {"ThroatSaddle": P["ThroatSaddle"], **kit.throat_contents(), "throat screws": kit.throat_screws()}.items()]
    return out


def patch_view(neck, low=10.0, wide=80.0, n=20000):
    """What the GNSS patch in the tracker's nose can see: degrees its face is off straight up, and the share of the sky
    above `low` degrees that no pod hides and that is within `wide` degrees of straight out from its face.
    The pods count as solid boxes. Reflections and the antenna's own pattern are left out."""
    up = np.radians(pods.NOSE_A)
    face = np.array([-np.sin(up), 0, np.cos(up)])
    z = np.sin(np.radians(low)) + (np.arange(n) + .5) / n * (1 - np.sin(np.radians(low)))       # even over the sky
    a = np.arange(n) * np.pi * (3 - 5 ** .5)
    rays = np.c_[np.sqrt(1 - z * z) * np.cos(a), np.sqrt(1 - z * z) * np.sin(a), z]
    b = pods.contents("tracker")["patch"].bounding_box()
    eye = np.array([(b[i] + b[i + 3]) / 2 for i in range(3)]) + face * pods.PATCH[2] / 2
    hidden = np.zeros(n, bool)
    for p, (side, _) in POD_TURN.items():
        x, h, tilt, _ = (float(v) for v in neck.at(POD_AT, RIDE + STRAP_T))
        c, s = np.cos(np.radians(tilt)), np.sin(np.radians(tilt))
        axes = np.array([[side * c, 0, -s], [0, 1, 0], [side * s, 0, c]])
        at = np.array([side * x, 0, h])
        if p == "tracker":
            eye, face = at + eye @ axes, face @ axes
        q, d = axes @ (eye - at) - [0, 0, pods.HEIGHT[p] / 2], rays @ axes.T
        half = np.array([pods.POD_X, pods.POD_Y, pods.HEIGHT[p]]) / 2
        with np.errstate(divide="ignore"):
            t = np.sort([(-half - q) / d, (half - q) / d], axis=0)
        hidden |= t[1].min(1) > np.maximum(t[0].max(1), 0) + 1e-6
    return float(np.degrees(np.arccos(face[2]))), float((~hidden & (rays @ face > np.cos(np.radians(wide)))).mean())


def neck_solid(neck, length, shrink=1.0):
    t = np.linspace(0, 2 * np.pi, 400, endpoint=False)
    cs = CS([np.c_[(neck.a - shrink) * np.cos(t), (neck.b - shrink) * np.sin(t)]])
    return cs.extrude(length).translate((0, 0, -length / 2)).rotate((90, 0, 0))
