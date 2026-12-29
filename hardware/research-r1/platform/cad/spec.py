"""Numbers that more than one part of the R1 platform depends on, from Pannier 15A. Millimetres.

Pod frame: -X points up the strap to the ridge of the neck, +X down to the
throat, Y along the spine, +Z away from the neck. Z = 0 is the pod's outside
floor and the strap lies under it from Z = -STRAP_T to 0. The long side of a pod
runs along the neck, where the hide is straight; the short side wraps round it.
The tracker pod sits at +s, unturned. The battery pod sits at -s, turned half a
turn about Z, so its Y is the other way round in the world.
"""
from itertools import product

import loadout

STRAP_W, STRAP_T = 50.8, 4.0      # widest strap the clamps take; 3 to 4 compressed is checked
STRAP_BUY = 44.45                 # the strap to buy, 1 3/4 in. The bridge is threaded onto it, so its slots fit only this
POD_X, POD_Y, POD_R = 76.0, 124.0, 11.0     # outline: round the neck, along the neck, corner
STRAP_Y = {"tracker": -14.0, "battery": 14.0}   # strap centre in each pod: the same world line
CLAMP = list(product((-33.6, 33.6), (-30.0, 30.0)))   # M3 clamp screws about the strap centre
SEAT = 3.0                        # plastic under a clamp screw head
CLAMP_SCREW = 10.0                # M3 x 10 from below: 3 to 4 mm bites into the pod
PAD = (78.0, 64.0, 5.0)           # closed-cell neoprene at the ridge: along the strap, along the spine, thick
PAD_SLIT = 33.5                   # X of the two slits the strap is threaded through: the pad is under it between them
NUT_W, NUT_T = 5.7, 2.0           # side pocket for an M3 square nut, DIN 562, 5.5 x 1.8
TAIL = 7.0                        # length of the cable boot outside the pod
RIDE = 3.0                        # thinnest saddle, between strap and hide
ARCH_POD = 180.0                  # flatter than any neck at the pods (136, 142, 149)
CABLE = 6.2                       # 8-core cable over the nape: the only lead outside the pods
LEAD_GAP = 0.25                   # room round it
CABLE_EDGE_Z = 5.3                # cable centre where it passes through the pod's upper side, at the lid joint
CABLE_EDGE_A = 17.0               # its slope there: the strap leans 16 to 19 degrees less than the pod, so the cable enters without a kink
EXIT = {"tracker": 26.6, "battery": -26.6}      # Y where it leaves each pod
GAP = 80.0                        # open strap between the pods, the same on every neck, so one cable fits all (study.py)
POD_AT = (GAP + POD_X) / 2        # pod centre from the ridge along the strap
PATCH = (28.0, 28.0, 8.0)         # 1575R-A. 28 scaled from a photo, 8 is a guess: measure it
BAR = (50.8, 114.3, 12.7)         # mild steel, 2 x 4 1/2 in: two stacked 1/4 in plates cut with their holes, or one 1/2 in bar drilled
BAR_HOLE, BAR_R, BAR_EDGE = 4.0, 5.0, 1.0       # plain holes, no thread; corner radius; edges broken by this much
ARCH_THROAT = 90.0                # under-throat hide radius is 52 to 90
STEEL = 7.85e-3                   # g per mm3

loadout.tune(globals())           # a collar folder may override any of these
