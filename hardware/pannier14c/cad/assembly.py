"""Pannier 14C put together on a model neck, for verify.py and render.py. Millimetres.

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
    """Bridge, cable or coax, drawn flat, laid over the ridge."""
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
    out.append(("PatchCap", place(n, line(P["PatchCap"]), 0, STRAP_T + PAD[2])))
    if bought:
        out += [(k, over_nape(n, s) if k in ("cable", "coax") else place(n, line(s), 0, STRAP_T + PAD[2])) for k, s in kit.nape_contents(n).items()]
    low = girth / 2
    out += [(k, place(n, line(s), low, kit.THROAT_RIDE + STRAP_T)) for k, s in
            {"ThroatSaddle": P["ThroatSaddle"], **kit.throat_contents(), "throat screws": kit.throat_screws()}.items()]
    return out


def neck_solid(neck, length, shrink=1.0):
    t = np.linspace(0, 2 * np.pi, 400, endpoint=False)
    cs = CS([np.c_[(neck.a - shrink) * np.cos(t), (neck.b - shrink) * np.sin(t)]])
    return cs.extrude(length).translate((0, 0, -length / 2)).rotate((90, 0, 0))
