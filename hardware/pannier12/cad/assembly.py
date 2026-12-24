"""Pannier 12A put together on a model neck, for verify.py and render.py. Millimetres.

World: X across the neck toward the tracker side, Y along the spine, Z up. The
neck is balance.Neck, a smooth ellipse. Rigid parts sit on the hide's tangent;
the strap and the TPU cover follow the curve.
"""
import numpy as np

import balance as bal
import pods
import strapkit as kit
from shape import CS, box
from spec import POD_X, RIDE, SITE, STRAP_T, STRAP_Y

LINE_Y = STRAP_Y["tracker"]                      # the strap's centre line in the world
POD_TURN = {"tracker": (1, 0), "battery": (-1, 180)}


def place(neck, s, at, height, turn=0):
    """Rigid part to the neck: its Z = 0 sits height off the hide at strap position at."""
    x, z, tilt, _ = neck.at(at, height)
    return s.rotate((0, 0, turn)).rotate((0, float(tilt), 0)).translate((float(x), 0, float(z)))


def rise(neck, s):
    """How far the strap's underside is off the hide: it climbs onto each saddle."""
    s = (np.asarray(s, float) + neck.girth / 2) % neck.girth - neck.girth / 2
    pod = np.clip((POD_X / 2 + 25 - np.abs(np.abs(s) - SITE * neck.girth)) / 25, 0, 1) * RIDE
    throat = np.clip((34.4 + 25 - np.abs(np.abs(s) - neck.girth / 2)) / 25, 0, 1) * kit.THROAT_RIDE
    return np.maximum(pod, throat)


def wrap(neck, s, step=3.0):
    """Soft part drawn flat, X along the strap from the ridge, Z above the strap's top face."""
    def bend(p):
        x, z, _, _ = neck.at(p[:, 0], STRAP_T + rise(neck, p[:, 0]) + p[:, 2])
        return np.c_[x, p[:, 1], z]
    return s.refine_to_length(step).warp_batch(bend)


def collar(girth=1070, bought=True):
    """[(name, solid)] for the whole collar on a neck of this girth."""
    n, line = bal.Neck(girth), lambda s: s.translate((0, LINE_Y, 0))
    P = {k: v[0] for k, v in kit.PARTS.items()}
    # Two halves: a warp cannot close a ring on itself.
    out = [("strap", wrap(n, line(box(sx * girth / 4, 0, -STRAP_T, girth / 2, 44.45, STRAP_T)))) for sx in (-1, 1)]
    for p, (side, turn) in POD_TURN.items():
        at = side * SITE * girth
        out += [(k, place(n, s, at, RIDE + STRAP_T, turn)) for k, s in pods.SHELLS[p].items()]
        out.append(("PodSaddle", place(n, P["PodSaddle"].translate((0, STRAP_Y[p], 0)), at, RIDE + STRAP_T, turn)))
        out += [(k, place(n, s, at, RIDE + STRAP_T, turn)) for k, s in pods.contents(p).items() if k != "spare" and (bought or k == "panel")]
    cover = kit.cover(girth)
    out += [("CableCover", wrap(n, line(cover))), ("CableCoverB", wrap(n, line(cover.mirror((1, 0, 0)))))]
    keep = P["NapeKeeper"]
    out += [("NapeKeeper", wrap(n, line(keep))), ("NapeKeeper", wrap(n, line(keep.mirror((1, 0, 0)))))]
    out.append(("NapePad", place(n, line(P["NapePad"]), 0, STRAP_T)))
    if bought:
        for k, s in kit.nape_contents(girth).items():
            out.append((k, wrap(n, line(s)) if k in ("cable", "coax") else place(n, line(s), 0, STRAP_T)))
    low = girth / 2
    out += [(k, place(n, line(s), low, kit.THROAT_RIDE + STRAP_T)) for k, s in
            {"ThroatShoe": P["ThroatShoe"], "ThroatSaddle": P["ThroatSaddle"], **kit.throat_contents()}.items()]
    return out


def neck_solid(neck, length, shrink=1.0):
    t = np.linspace(0, 2 * np.pi, 400, endpoint=False)
    cs = CS([np.c_[(neck.a - shrink) * np.cos(t), (neck.b - shrink) * np.sin(t)]])
    return cs.extrude(length).translate((0, 0, -length / 2)).rotate((90, 0, 0))
