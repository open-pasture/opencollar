"""R1-04 Osprey: Falcon plus a MAX-M10S, a second GNSS antenna, a switched supply and a third INA228.

    cd ../platform
    python -B cad/build.py  ../osprey/collar.py     writes ../osprey/stl: only TrackerShell differs from the common set
    python -B cad/verify.py ../osprey/collar.py     the platform's checks
    python -B ../osprey/check.py ../osprey/collar.py     Osprey's own: second nose, receiver module, leads, antenna table

Frames and words are the platform's (spec.py). Modules of the platform are imported inside functions, because
loadout.py runs this file before they exist.
"""
from loadout import Row

NAME = "Osprey"

# Two of the same antenna: Quectel YFGA025E3DM, data sheet V2.1, section 2. 25.00 +-0.35 square, 6.90 +-0.40 thick, and a solder
# bump of 0.6 at most on its face. The bump stands in the slot's 0.6 of air. Its 100 +-3 lead leaves the middle of one edge.
PATCH = (25.4, 25.4, 7.5)
PITCH = 27.4                      # middle to middle: one 1.4 wall between the two slots
SECOND_Y = -PITCH                 # the second antenna, on the side away from the cable boot
OUT = 2.8                         # both slots stand this much further out than Falcon's, so that the Kit's USB socket clears the second one
NUMBERS = {
    "PATCH": PATCH,
    "NOSE_AT": (-31.8 - OUT, 22.9),
    "LEAD_WAY": (-33.0 - OUT, -29.5 - OUT, 20.5, 24.8),
    "BAR": (50.8, 120.65, 12.7),  # 4 3/4 in throat bar, 32 g more. No new print
}
LTE_Y = -15.0                     # the LTE sticker's middle, on the lower wall instead of the end wall

# The receiver module: a third INA228 taped to the back of the MAX-M10S board, its parts facing the carrier.
INA_AT, INA_TOP = (-25.8, -19.2), 17.2            # corner nearest the ridge and the Kit; its back, 1 mm of tape under the MAX-M10S
J9_TOP = 7.2 + 8.5                                # the 4-pin socket with no pins in it: 8.5 tall (carrier SPEC.md section 1)
LTE_JACK = (22.44, -40.22, 22.2)                  # Kit drawing: 6.35 from its left edge, 2.54 from its end


def second(s):
    return s.translate((0, SECOND_Y, 0))


def double_nose():
    """Two noses and what fills the valley between them, without a third lead groove at its back."""
    import pods
    from shape import box
    mid = pods.nose() ^ pods.nosed(box(0, 0, -1.4, 200, 200, 90))
    return pods.nose() + mid.translate((0, SECOND_Y / 2, 0)) + second(pods.nose())


def reshape(name, s):
    """The tracker's lid gets one wide nose with two slots in it. Nothing else printed changes."""
    if name != "TrackerShell":
        return s
    import numpy as np
    import pods
    from shape import box
    if (s ^ box(-50, 0, 0, 20, 5, 30)).is_empty():               # the seal corner's coupon is cut from a lid with no nose
        return s
    s = s + double_nose()
    return (s - pods.slot() - second(pods.slot())).warp_batch(lambda q: np.round(q, 3))


def patch():
    import pods
    from shape import box
    return pods.nosed(box(-PATCH[0] / 2, 0, .2, *PATCH))


def lte():
    """The platform's sticker, turned onto the wall that faces the throat."""
    import pods
    return pods.lte().rotate((0, 0, 90)).translate((pods.POD_X / 2 - pods.POD_Y / 2, LTE_Y, 0))


def module_ina():
    """Adafruit 5832 with its terminal block left off."""
    import parts
    from shape import add, box
    s = parts.plate(parts.ADA, 20.32, 2.5, [(2.54, 17.78), (22.86, 17.78)]) + box(12.7, 9.3, 1.58, 18.0, 8.6, 1.7)
    s += add(box(x, 8.89, 1.58, 4.8, 7.4, 2.95) for x in (2.4, 23.0))
    return _hung(s)


def _hung(s):
    """INA228 board frame to the pod: face down, pin row toward the ridge, board x along the pod's Y."""
    return s.rotate((180, 0, 0)).rotate((0, 0, 90)).translate((*INA_AT, INA_TOP))


def module_plug():
    import parts
    return _hung(parts.ports(sides=(1,)))


def carrier_parts():
    """The platform's, but nothing stands in the MAX-M10S's 4-pin socket J9."""
    import parts
    import pods
    return parts.carrier_parts() - pods.board(40.4, 2.4, 50.7, 5.1, J9_TOP, 30)


def receiver():
    import parts
    return next(r for r in parts.ROWS if r.name == "MAX-M10S").shape()


def pipe(points, d):
    import parts
    return parts.pipe(points, d)


# Middle lines of the leads, pod X, Y, Z.
LEAD_M10 = [(-31.6, 0, 23.2), (-30.6, 3.0, 23.6), (-27.0, 10.0, 23.6), (-26.0, 17.5, 23.6), (-23.5, 24.0, 21.5), (-20.6, 33.0, 20.4), (-20.6, 47.0, 20.4), (-17.7, 50.2, 20.4)]
LEAD_KIT = [(-31.6, SECOND_Y, 23.2), (-29.5, SECOND_Y, 23.5), (-18.0, -29.5, 23.5), (14.0, -32.6, 23.5), (19.5, -32.6, 23.5)]
LEAD_LTE = [(25.8, -40.2, 21.0), (29.0, -42.5, 20.0), (31.6, -41.0, 19.0), (32.2, -37.0, 18.5)]
# CUE_R (J12, 38.0 along the carrier's bottom edge), past the IMU's end, under the MAX-M10S's edge, to the INA228's Qwiic socket.
FEED = [(29.7, -8.0, 13.2), (29.3, 1.0, 13.2), (25.0, 4.9, 14.6), (2.5, 4.9, 14.6), (-4.0, 8.2, 14.4), (-10.0, 12.6, 14.0), (-12.6, 12.6, 14.0)]


def feed_plug():
    import parts
    import pods
    from shape import box
    return box(*pods.on_carrier(38.0, 58.5 + 2.65), 11.25, 5.3, 7.4, .7)


NEAR = "Quectel YFGA025E3DM data sheet V2.1, drawing, at its largest"
ANT, SW = "Compact GNSS antenna and short SMA lead", "GNSS load switch, harness and retention"
ADD = [
    Row("GNSS patch", "tracker", PATCH, (-46.0, 0.0, 1.0), "maker", NEAR, "MAX-M10S bias, 3.2 V through 33 ohm. It is passive and draws nothing",
        item=ANT, grams=11.8, ride="shell", colour="#e3b04b", shape=patch),
    Row("second GNSS patch", "tracker", (22.1, 25.4, 24.3), (-46.0, SECOND_Y, 1.0), "maker", NEAR + ": 25 x 25 x 7.5, lying at 50 degrees", "Passive: the Kit's own amplifier is behind its socket",
        item="Makerdiary nRF9151 Connect Kit", grams=11.8, ride="shell", colour="#f0cf86", shape=lambda: second(patch())),
    Row("GNSS lead", "tracker", (14.3, 50.2, 4.0), (-25, 25, 20), "maker", "1.13 mm coax, 100 +-3, on the antenna", "", item=ANT, kind="room", ride="through",
        colour="#22292c", shape=lambda: pipe(LEAD_M10, 1.2)),
    Row("GNSS lead joint", "tracker", (6.0, 2.8, 4.0), (-14.0, 50.25, 18.45), "assumed", "U.FL plug pressed on the adapter's end, its lead leaving toward the ridge", "", item=ANT, kind="room", ride="through",
        colour="#c9a24b"),
    Row("second GNSS lead", "tracker", (53.0, 6.0, 2.0), (-7, -30, 23), "maker", "1.13 mm coax, 100 +-3, on the antenna", "", kind="room", ride="through",
        colour="#22292c", shape=lambda: pipe(LEAD_KIT, 1.2)),
    Row("spare lead", "tracker", (25.0, 22.0, 1.9), (-13.5, -8.0, 22.95), "assumed", "the leads' slack, one flat turn each over the receiver", "", kind="room", ride="through", colour="#5a6266"),
    Row("LTE antenna", "tracker", (1.0, 42.0, 11.0), (35, LTE_Y, 14.0), "assumed", "scaled from a photo", "Kit LTE socket", item="Makerdiary nRF9151 Connect Kit", grams=8,
        ride="shell", colour="#2a9d8f", shape=lte),
    Row("LTE lead", "tracker", (10.0, 6.0, 3.0), (30, -40, 19), "assumed", "about 49 long, from a photo", "", kind="room", ride="through", colour="#22292c", shape=lambda: pipe(LEAD_LTE, 1.2)),
    Row("carrier parts", "tracker", (57.3, 63.0, 11.0), (0, 0, 7.2), "maker", "carrier SPEC.md sections 6 and 8: sockets 8.5, pins 2.5", "On the carrier", step=2, i2c=0x36,
        pins=(*range(11), 11, 12, 13, 14, 15, 21, 28, 29, 30, 31), colour="#22292c", shape=carrier_parts),
    Row("MAX-M10S", "tracker", (30.48, 38.1, 6.0), (-13.67, -3.25, 18.2), "maker", "SparkFun GPS-18037 board file; heights are estimates: 4.6, and 6 at the jack",
        "Switched 3.3 V through the receiver INA228, into its J3 holes. Pin 2 of J5 and all of J3's pins are left out of the sockets", item="SparkFun GPS-18037 MAX-M10S breakout", grams=9, step=4, i2c=0x42,
        pins=(22, 23, 24, 26, 27), colour="#c8553d", shape=receiver),
    Row("receiver INA228", "tracker", (20.32, 25.4, 4.55), (INA_AT[0] + 10.16, INA_AT[1] + 12.7, INA_TOP - 4.55), "maker", "Adafruit 5832 board file, terminal block left off",
        "Switched 3.3 V, before its own shunt", item="Adafruit 5832 INA228", grams=2.3, step=3, i2c=0x45, colour="#2f6f8f", shape=module_ina),
    Row("receiver INA228 plug", "tracker", (7.4, 5.3, 3.1), (-16.9, 8.9, 12.5), "assumed", "carrier SPEC.md: plug with its wires turned", "", item=SW, kind="room", colour="#e8e2cf", shape=module_plug),
    Row("receiver module wires", "tracker", (6.6, 19.6, 0.9), (-25.6, -6.6, 17.25), "assumed", "five 30 AWG wires from the INA228's pin row to the MAX-M10S's J3 holes", "",
        item=SW, grams=1, kind="room", colour="#d9822b"),
    Row("receiver feed", "tracker", (43.0, 20.0, 3.0), (8, 2, 13), "assumed", "Qwiic cable, 100 long, four 28 AWG wires in a 2.6 bundle", "Switched 3.3 V from the carrier's U3, a TPS2553", item=SW, grams=1.5,
        kind="room", colour="#e4572e", shape=lambda: pipe(FEED, 2.6) + feed_plug()),
]
