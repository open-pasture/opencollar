"""Numbers that more than one Pannier 12A part depends on. Millimetres.

Pod frame: -X points up the strap to the ridge of the neck, +X down to the
throat, Y along the spine, +Z away from the neck. Z = 0 is the pod's outside
floor and the strap lies under it from Z = -STRAP_T to 0. The long side of a pod
runs along the neck, where the hide is straight; the short side wraps round it.
The tracker pod sits at +s, unturned. The battery pod sits at -s, turned half a
turn about Z, so its Y is the other way round in the world.
"""
from itertools import product

STRAP_W, STRAP_T = 50.8, 4.0      # widest strap; 3 to 4 compressed is checked
POD_X, POD_Y, POD_R = 76.0, 124.0, 11.0     # outline: round the neck, along the neck, corner
STRAP_Y = {"tracker": -14.0, "battery": 14.0}   # strap centre in each pod: the same world line
CLAMP = list(product((-33.6, 33.6), (-30.0, 30.0)))   # M3 clamp screws about the strap centre
SEAT = 3.0                        # plastic under a clamp screw head
CLAMP_SCREW = 10.0                # M3 x 10 from below: 3 to 4 mm bites into the pod
RIDE = 3.0                        # thinnest saddle, between strap and hide
ARCH_POD = 420.0                  # flatter than any neck at the pods (237, 338, 411)
CABLE, COAX = 6.2, 2.0            # 8-core cable and GNSS lead over the nape
LEAD_GAP = 0.25                   # room round each lead
CABLE_EDGE_Z = 0.45               # cable centre where it passes under the pod's upper edge
COAX_AT = (-3.6, -2.1)            # coax centre from the cable centre: toward the strap, down
EXIT = {"tracker": 25.0, "battery": -25.0}      # Y where both leave each pod's floor
SITE = 0.21                       # pod centre from the ridge, as a share of neck girth (study.py)
PATCH = (28.0, 28.0, 8.0)         # 1575R-A. 28 scaled from a photo, 8 is a guess: measure it
BAR = (50.8, 101.6, 6.35)         # 2 x 1/4 in mild steel flat bar, 4 in long, one per collar
ARCH_THROAT = 90.0                # under-throat hide radius is 52 to 90
STEEL = 7.85e-3                   # g per mm3
