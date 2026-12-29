"""R1-05 Swift: the platform's cue place, plus a timeout and lockout board with a parking socket.

    cd ../platform && ~/pannier-venv/bin/python -B cad/verify.py ../swift/collar.py
    cd ../platform && ~/pannier-venv/bin/python -B ../swift/check.py          Swift's own checks

Cues are sound and vibration only. The board stands on edge between the cue boards and the pack, its back taped to the
pack's two printed stops. No printed part changes. The circuit is a proposal: it has not been laid out, built or tested.
"""
from loadout import Row
from shape import add, box

NAME = "Swift"
NUMBERS = {"BAR": (50.8, 120.65, 12.7)}         # 4 3/4 in throat bar: steel, no new print

# The board, in the battery pod's frame. Its back is toward the pack.
X0, X1, STEP = -20.0, 26.0, -3.0                # ends, and where the tall part stops
Z0, LOW, HIGH = 5.7, 16.2, 21.4                 # lower edge, top edge under the plugs, top edge of the tall part
FACE, PCB = -25.0, 1.6                          # parts stand on the FACE side, toward the cue boards
SH = (6.0, 2.95, 4.25)                          # JST-SH 4 side-entry socket as it stands: X, Y, Z
QT = (7.4, 3.1, 5.3)                            # room for its plug with the wires turned
SOCKETS = {"cue parts": 5.5, "park": 13.5, "live": 21.5}
PARTS_Z = 9.6                                   # below this the face is bare: the harness cores pass there
TALLEST = 1.45                                  # SOT-23-6


def span(x0, x1, y0, y1, z0, z1):
    return box((x0 + x1) / 2, (y0 + y1) / 2, z0, x1 - x0, y1 - y0, z1 - z0)


def pcb():
    return span(X0, X1, FACE, FACE + PCB, Z0, LOW) + span(X0, STEP, FACE, FACE + PCB, Z0, HIGH)


def board():
    chips = span(X0 + .5, STEP - .5, FACE - TALLEST, FACE + .01, PARTS_Z, HIGH - .5) + span(STEP - .6, X1 - .5, FACE - TALLEST, FACE + .01, PARTS_Z, 11.9)
    button = span(-2.6, .9, FACE - 1.35, FACE + .01, LOW - 2.9, LOW + .5)
    return pcb() + chips + button + add(box(x, FACE - SH[1] / 2 + .005, LOW - SH[2], SH[0], SH[1] + .01, SH[2]) for x in SOCKETS.values())


def plug(name):
    return box(SOCKETS[name], FACE - QT[1] / 2, LOW + .01, *QT)


def cores():
    """Eight cores laid flat from the cable's sleeve to the plugs, below the board's parts and over the motor."""
    return span(-21.0, 13.0, -30.1, FACE - .1, Z0, 9.4) + span(12.9, 19.0, -31.9, FACE - .1, Z0, 9.4)


def lead():
    """Four 28 AWG wires on edge: over the guard's near side, then down between it and the fuse's room to the driver's plug."""
    return span(2.0, 13.3, -30.8, -28.2, 17.0, 20.5) + span(11.8, 13.3, -39.5, -30.7, 10.0, 20.4)


def motor_wires():
    """Two thin wires from the driver's motor pads, down past the buzzer board and along the floor."""
    return span(-1.0, 8.0, -32.9, -31.5, 7.5, 9.8) + span(6.3, 8.0, -32.9, -31.5, 2.8, 7.6) + span(6.3, 16.3, -32.9, -30.3, 2.8, 4.6)


PRT = "Qwiic and motor leads, restraint"
ADD = [
    Row("cue timeout board", "battery", (X1 - X0, 4.55, HIGH - Z0), ((X0 + X1) / 2, FACE - .7, Z0), "assumed",
        "outline round real packages: TI, JST and board-file sizes; no layout yet", "Cue rail from the pink core. Its memory from the battery through 1 k",
        item="Independent output timeout and inhibit", grams=5, step=7, colour="#6a3d8f", shape=board),
    Row("harness cue plug, in LIVE", "battery", QT, (21.5, FACE - QT[1] / 2, LOW), "assumed", "carrier SPEC.md: plug with its wires turned", "", item=PRT, grams=.3, kind="room", colour="#e8e2cf", shape=lambda: plug("live")),
    Row("red blank plug, in PARK", "battery", QT, (13.5, FACE - QT[1] / 2, LOW), "assumed", "empty JST-SH 4 housing with a flag", "", item=PRT, grams=.3, kind="room", colour="#d0342c", shape=lambda: plug("park")),
    Row("cue lead plug", "battery", QT, (5.5, FACE - QT[1] / 2, LOW), "assumed", "carrier SPEC.md: plug with its wires turned", "", item=PRT, grams=.4, kind="room", colour="#e8e2cf", shape=lambda: plug("cue parts")),
    Row("cue lead", "battery", (11.3, 11.3, 10.5), (7.6, -34, 10), "assumed", "50 mm Qwiic cable, 28 AWG", "", item=PRT, grams=.4, kind="room", colour="#d9822b", shape=lead),
    Row("motor wires", "battery", (17.3, 2.6, 7.0), (7.6, -31.6, 2.8), "assumed", "the motor's own two leads", "", item=PRT, kind="room", colour="#d9822b", shape=motor_wires),
    Row("harness cores B", "battery", (40.0, 6.8, 3.7), (-1, -28.5, Z0), "assumed", "eight 26 AWG cores, 1.3 round, laid flat. The platform does not draw them in this pod", "", item="Sealed A–B harness and panel leads", kind="room", colour="#d9822b", shape=cores),
]
