"""Osprey with its second antenna in a hard cap on the nape. TRIAL: compare with research-r1/osprey, which puts both antennas in one nose.

Everything inside the pods is research-r1/osprey's own table. This file takes the double nose away again, so all five collars
keep the same tracker lid, and brings the second antenna's lead in beside the cable. nape.py draws the cap, bridge and boot.
"""
import importlib.util
from pathlib import Path

import loadout
from loadout import Row

_s = importlib.util.spec_from_file_location("double_nose", loadout.PLATFORM.parent / "osprey/collar.py")
nosed = importlib.util.module_from_spec(_s)
_s.loader.exec_module(nosed)

NAME = "Osprey"
ANT = (25.4, 25.4, 7.5)                       # Quectel YFGA025E3DM at its largest, one for each receiver
COAX = 1.13                                   # its own lead, 100 +-3 long
COAX_AT = (-2.94, -2.23)                      # lead's middle from the cable's: toward the strap and down, touching it
NUMBERS = {"BAR": nosed.NUMBERS["BAR"]}       # 4 3/4 in throat bar, as the double nose needs too


def first():
    """In the common lid's 28 mm slot. Foam tape takes up the 3 mm."""
    import pods
    from shape import box
    return pods.nosed(box(-ANT[0] / 2 - .2, 0, .2, *ANT))


def reshape(name, s):
    if name != "Bridge":
        return s
    import nape
    return nape.bridge()


JOINT = (-23.8, 27.6, 9.0, 17.0)              # U.FL plug in a U.FL socket, lying along Y over the cable: X, start, length, Z


def TO_JOINT():
    import pods
    x = -23.7
    y, z = pods.EXIT["tracker"] + COAX_AT[0], pods.lead_z(x) + COAX_AT[1]
    return [(x, y, z), (-23.2, y - 1.3, z + 2.0), (-23.4, y - 1.4, z + 5.0), (-23.8, 24.4, 16.0), (JOINT[0], JOINT[1], JOINT[3])]


def lead_in():
    """Through the boot, up to the joint, then on to the adapter's end."""
    import pods
    from shape import box, dot
    joint = box(JOINT[0], JOINT[1] + JOINT[2] / 2, JOINT[3] - 1.7, 3.4, JOINT[2], 3.4)
    boot = pods.swept("tracker", dot(*COAX_AT, COAX / 2), -pods.POD_X / 2 - pods.TAIL, -23.7)
    return boot + joint + nosed.pipe(TO_JOINT(), COAX) + nosed.pipe([(JOINT[0], JOINT[1] + JOINT[2], JOINT[3]), (-22.0, 40.0, 19.4), (-20.6, 47.0, 20.4), (-17.7, 50.2, 20.4)], COAX)


_keep = ("carrier parts", "MAX-M10S", "receiver INA228", "receiver INA228 plug", "receiver module wires", "receiver feed")
ADD = [r for r in nosed.ADD if r.name in _keep] + [
    Row("GNSS patch", "tracker", (22.1, 25.4, 24.3), (-46.0, 0.0, 1.0), "maker", nosed.NEAR + ": 25 x 25 x 7.5, lying at 50 degrees", "Passive: the Kit's own amplifier is behind its socket",
        item="Makerdiary nRF9151 Connect Kit", grams=11.8, ride="shell", colour="#f0cf86", shape=first),
    Row("cap lead", "tracker", (29.0, 28.0, 19.0), (-31, 36, 2), "maker", "1.13 mm coax on the antenna, a U.FL joint, then a 100 mm extension", "", item=nosed.ANT, kind="room", ride="through", colour="#22292c", shape=lead_in),
    Row("adapter plug", "tracker", (6.0, 2.8, 4.0), (-14.0, 50.25, 18.45), "assumed", "U.FL plug pressed on the adapter's end", "", item=nosed.ANT, kind="room", ride="through", colour="#c9a24b"),
]
