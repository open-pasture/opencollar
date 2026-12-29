"""R1-03 Kestrel: Falcon's collar, part for part. It logs 50 Hz motion and timed bursts, which is firmware, not hardware.

    cd platform && ~/pannier-venv/bin/python -B cad/verify.py ../kestrel/collar.py

No part is added. The IMU's two standoffs and four screws are in the platform's BOM but were never drawn, so the checks could not see them.
They are drawn here, because the IMU's hold is Kestrel's whole point. "carrier parts" is a solid block in the platform, so it gets two
wells for them: on the carrier's own PCB drawing the nearest part's pad is 3.6 mm from either hole. pods and parts are imported
late, because the platform loads this file before it has finished loading them. The IMU's block gets wells for the two screw heads too:
its place, size and axes are the platform's own.
"""
from loadout import Row

NAME = "Kestrel"
HOLES = [(17.34, 0.56), (17.34, -19.76)]                          # carrier H5 and H6 in the pod
MID = (17.34, -9.6)
UNDER, BZ, PLUGGED, TOP = 5.6, 7.2, 18.2, 19.8                     # carrier's two faces, IMU board's two faces
HEAD, HEAD_H = 4.0, 1.6                                           # M2 pan head, ISO 7045, largest


def standoffs():
    """4 mm hex, 11 long, and the heads of the two screws that come up through the carrier."""
    import parts
    import pods
    from shape import M, add, pin
    assert all(abs(a - b) < .01 for a, b in ((UNDER, pods.DECK), (BZ, parts.BZ), (PLUGGED, parts.PLUGGED)))
    assert all(abs(a - b) < .01 for h, x in zip(HOLES, (2.54, 22.86)) for a, b in zip(h, pods.on_carrier(26.5 + 25.4 - x, 33.5 + 15.24)))
    hexes = [M.cylinder(10.98, 2.31, 2.31, 6).translate((x, y, BZ + .01)) for x, y in HOLES]
    return add(hexes + [pin(x, y, UNDER - HEAD_H, HEAD, HEAD_H - .01) for x, y in HOLES])


def screws():
    from shape import add, pin
    return add(pin(x, y, TOP + .01, HEAD, HEAD_H) for x, y in HOLES)


def carrier_parts():
    import parts
    from shape import add, pin
    return parts.carrier_parts() - add(pin(x, y, 0, 5.2, 40) for x, y in HOLES)


def imu():
    import parts
    from shape import add, pin
    return parts.imu() - add(pin(x, y, TOP, 4.2, 9) for x, y in HOLES)          # the Qwiic sockets stop 2.6 short of the holes (board file)


ADD = [
    Row("carrier parts", "tracker", (57.3, 63.0, 11.0), (-2.15, -16.3, BZ), "maker", "carrier SPEC.md sections 6 and 8: sockets 8.5, pins 2.5", "On the carrier",
        step=2, i2c=0x36, pins=(*range(16), 21, 28, 29, 30, 31), colour="#22292c", shape=carrier_parts),
    Row("IMU standoffs", "tracker", (4.62, 24.32, 14.2), (*MID, UNDER - HEAD_H), "maker", "stock M2 female-female, 4 mm hex, 11 long; ISO 7045 heads below the carrier", "",
        item="Internal mounts and insulation", grams=2.2, step=1, colour="#c9a24b", shape=standoffs),
    Row("IMU", "tracker", (17.78, 25.4, 4.53), (10.99, -9.6, PLUGGED), "maker", "Adafruit 4502 board file and CAD", "Kit 3.3 V, pin 1 of J10",
        item="Adafruit 4502 ISM330DHCX", grams=2, step=4, i2c=0x6A, colour="#7a4b9a", shape=imu),
    Row("IMU screws", "tracker", (HEAD, 24.32, HEAD_H), (*MID, TOP), "maker", "two M2 x 5 pan heads, ISO 7045", "",
        item="Internal mounts and insulation", grams=0.4, step=5, colour="#d8d8d2", shape=screws),
]
