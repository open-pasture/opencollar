"""The one list of what goes in the two pods: size, whose number it is, place, which collars carry it, and what powers it.

Every row is a solid in the fit checks, the pictures and the mass sum. Letters in `collars`: F Falcon, W Wren,
K Kestrel, O Osprey, S Swift. A collar folder adds rows in its own file, see ../EXTEND.md.
"""
from itertools import product

from loadout import Row
import pods
from pods import (BUZZER, BUZZER_Z, CAN, CARD_AT, CARD_Z, CARRIER, CUP_H, CUP_WALL, DECK, FLOOR, GUARD, GUARD_AT, GUARD_Z, HAPTIC_Z, LTE, MODULES, MOTOR,
                  PACK, PACK_INA_AT, PACK_INA_Z, PACK_Y, PANEL, PLUG, PLUG_ROOM, PORT, QT, SHT_AT, SHT_Z, SOLAR_AT, SOLAR_Z, SPARE, SPARE_AT, TAIL, TOP, BOND,
                  VENT, at, board, cup, nosed, on_carrier, swept)
from shape import M, add, box, dot, ex, pin, rr
from spec import CABLE, PATCH, POD_X

BZ = DECK + CARRIER[2]            # the carrier's top face
PLUGGED = BZ + 11.0               # underside of the boards that plug into it (carrier SPEC.md section 8)
ADA = 25.4                        # every Adafruit board here is this long
PCB = 1.6
JACK_Z = PLUGGED + PCB            # the IMU's Qwiic sockets stand on this


def plate(l, w, cut, holes=()):
    """Board with its corners cut, lower left corner at 0, 0."""
    s = ex(rr(l, w, cut).translate((l / 2, w / 2)), 0.01, PCB - .02)
    return s - add(pin(x, y, -1, 2.5, 9) for x, y in holes) if holes else s


def ports(y=8.89, sides=(0, 1)):
    """Room for the Qwiic plugs in a board's two short sides."""
    return add(box(-QT[0] / 2 if k == 0 else ADA + QT[0] / 2, y, PCB, QT[0] - .02, QT[1], QT[2]) for k in sides)


def ina228():
    """Adafruit 5832 with the terminal block it comes with. Header row on the y = 2.54 edge, block on the far edge."""
    s = plate(ADA, 20.32, 2.5, [(2.54, 17.78), (22.86, 17.78)])
    s += box(12.7, 9.3, PCB - .02, 18.0, 8.6, 1.7)                                           # shunt, chip and capacitors
    s += add(box(x, 8.89, PCB - .02, 4.8, 7.4, 2.95) for x in (2.4, 23.0))                   # Qwiic sockets
    return s + box(12.65, 16.7, PCB - .02, 10.5, 7.2, 8.5) + box(12.7, 16.4, -1.2, 9.0, 2.0, 1.21)        # terminal block, and its pins below


def solar_ina():
    return ina228().translate((*SOLAR_AT, SOLAR_Z))


def turned(s):
    """A quarter turn that puts the board's y along +X and its x along -Y, lower corner at 0, 0."""
    return s.rotate((0, 0, -90)).translate((0, ADA, 0))


def pack_ina():
    return turned(ina228()).translate((*PACK_INA_AT, PACK_INA_Z))


def sht40():
    s = plate(ADA, 17.78, 2.5, list(product((2.54, 22.86), (2.54, 15.24))))
    s += box(12.7, 8.89, PCB - .02, 16.0, 9.0, 1.4) + add(box(x, 8.89, PCB - .02, 4.8, 7.4, 2.95) for x in (2.4, 23.0))
    return s.translate((*SHT_AT, SHT_Z))


CARD_TIP = CARD_AT[1] + 27.1      # end of the card, 4.3 past the board


def card():
    return box(CARD_AT[0] + 12.7, CARD_TIP - 7.5, CARD_Z + PCB + .3, 11.0, 15.0, 1.0)


def card_board():
    """Adafruit 4682. Its 9 pads are toward the Kit, its card toward the free end."""
    s = plate(ADA, 22.86, 2.5, [(2.54, 20.32), (22.86, 20.32)]) + box(12.7, 15.4, PCB - .02, 14.6, 14.9, 1.9)
    return s.translate((*CARD_AT, CARD_Z)) - box(CARD_AT[0] + 12.7, CARD_TIP - 7.5, CARD_Z + PCB + .28, 11.1, 15.2, 1.04)


def carrier_parts():
    """Everything soldered on the carrier but the harness socket. Low parts: the Qwiic sockets are the tallest, 2.95."""
    low = board(1, .6, 64, 57.9, BZ + .01, BZ + 3.1)
    rows = [board(x - 1.3, 4.31 - 1.3, x + 1.3, 4.31 + 48.26 + 1.3, BZ + .01, PLUGGED) for x in (3.5, 21.28)]          # Kit
    rows += [board(27.77 - 1.3, 7.55, 27.77 + 1.3, 27.93, BZ + .01, PLUGGED), board(40.44, 2.47, 50.66, 5.07, BZ + .01, PLUGGED)]        # GNSS breakout: fitted on every board, empty on four
    return low + add(rows) + board(27.74, 34.74, 50.66, 37.34, BZ + .01, PLUGGED)                                        # IMU


def imu():
    """Adafruit 4502 turned half a turn on its 9-pin socket: its pin row is toward the ridge (-X)."""
    return board(26.5, 33.5, 51.9, 51.28, PLUGGED + .01, PLUGGED + 4.53)


def kit():
    return board(2.23, .5, 22.55, 56.38, PLUGGED + .01, PLUGGED + 4.26) + board(7.9, -1, 16.9, 1, BZ + 12, PLUGGED + 4.26)


def pipe(points, d):
    ball = [M.sphere(d / 2, 12).translate(tuple(q)) for q in points]
    return add((a + b).hull() for a, b in zip(ball, ball[1:]))


# Coax from the joint, round the GNSS breakout's RF jack (Osprey), across its place, to over the Kit's GPS socket.
JOINT = (-23.0, 19.0, 17.6)
GPS_JACK = (*on_carrier(16.2, 53.84), PLUGGED + 1 + 1.25)          # Kit drawing: 6.35 from its right edge, 2.54 from its end
COAX = [(-20.5, 18.2, 22.2), (-20.5, 16.8, 24.35), (-19.0, 8.0, 24.35), (2, -16, 24.35), (22, -27.0, 24.35), (*GPS_JACK[:2], 23.4)]
WIRES_A = [(-13.0, 22.0, 10.2, 18.0, 5.0, 5.3), (13.0, 24.1, 13.4, 22.0, 5.2, 4.6)]      # x, y, z, size: the harness cores, from the boot to J13
LOOM = [(17.6, -9.6, 22.8, 4.0, 24.0, 0.9), (11.6, -24.25, 19.6, 16.0, 3.7, 4.1)]         # over the IMU's edge, then down beside the Kit


def rooms(blocks):
    return add(box(*b) for b in blocks)


def ntc(side):
    """Bead in the hollow over the pack's round shoulder, and its lead along the shoulder to the free end."""
    r, a = PACK[2] / 2, 35.0
    import math
    x = side * (PACK[0] / 2 - r + (r + 1.75) * math.cos(math.radians(a)))
    z = pods.PACK_Z + r + (r + 1.75) * math.sin(math.radians(a))
    return M.sphere(1.65, 24).translate((x, PACK_Y, z)) + pipe([(x, PACK_Y, z), (x, -14.0, z)], 2.0)


def cue_boards():
    bx, by = at(pods.CUE_POD, BUZZER)
    return bx, by


bx, by = cue_boards()
P, CUE, R = "through", pods.CUE_POD, "room"
ROWS = [
    # ---------------------------------------------------------------- tracker pod
    Row("carrier", "tracker", (CARRIER[1], CARRIER[0], CARRIER[2]), (*on_carrier(CARRIER[0] / 2, CARRIER[1] / 2), DECK), "maker", "our own board, carrier SPEC.md rev A3", "Battery through BQ24074 OUT; its small parts from the Kit's 3.3 V",
        item="Module carrier and keyed headers", grams=29, step=1, colour="#1f6f4a", shape=lambda: ex(rr(CARRIER[1], CARRIER[0], 2).translate(on_carrier(CARRIER[0] / 2, CARRIER[1] / 2)), DECK + .01, CARRIER[2] - .01)),
    Row("carrier parts", "tracker", (57.3, 63.0, 11.0), (*on_carrier(32.5, 29.25), BZ), "maker", "carrier SPEC.md sections 6 and 8: sockets 8.5, pins 2.5", "On the carrier", step=2, i2c=0x36, pins=(*range(11), 11, 12, 13, 14, 15, 21, 28, 29, 30, 31), colour="#22292c", shape=carrier_parts),
    Row("harness socket and plug", "tracker", (22.0, 17.0, 6.0), (*on_carrier(64.5, 46), BZ), "assumed", "carrier layout.py; plug and wire room as in 15A", "", item="Sealed A–B harness and panel leads", grams=3, kind=R, colour="#e8e2cf",
        shape=lambda: board(56.0, 35, 65.01, 57, BZ + 3.11, BZ + 6) + board(65.01, 35, 73, 57, BZ, BZ + 6)),
    Row("cue and panel plugs", "tracker", (PLUG_ROOM, 25.0, 4.0), (*on_carrier(38, 58.5 + PLUG_ROOM / 2), BZ), "assumed", "carrier SPEC.md: plug with its wires turned up", "", kind=R, colour="#e8e2cf",
        shape=lambda: board(25.5, 58.51, 50.5, 58.5 + PLUG_ROOM, BZ + .01, BZ + 4)),
    Row("SIM card", "tracker", (14.3, 12.3, 0.7), (*on_carrier(12.39, 48.6), PLUGGED - 1.37), "maker", "4FF is 12.3 x 8.8 x 0.67; in the Kit's socket, Makerdiary drawing rev A", "Kit", item="Hologram Hyper nano-SIM (4FF)", grams=0.3, colour="#c9a24b",
        shape=lambda: board(6.24, 41.4, 18.53, 55.73, PLUGGED - 1.37, PLUGGED)),
    Row("Connect Kit", "tracker", (57.4, 20.32, 4.26), (*on_carrier(12.39, 27.7), PLUGGED), "maker", "Makerdiary drawing rev A", "BQ24074 OUT to its battery socket J2, 3.6 to 4.5 V", item="Makerdiary nRF9151 Connect Kit", grams=20, step=4, colour="#b5382f", shape=kit),
    Row("IMU", "tracker", (17.78, ADA, 4.53), (*on_carrier(39.2, 42.39), PLUGGED), "maker", "Adafruit 4502 board file and CAD", "Kit 3.3 V, pin 1 of J10", item="Adafruit 4502 ISM330DHCX", grams=2, step=4, i2c=0x6A, colour="#7a4b9a", shape=imu),
    Row("IMU Qwiic plug", "tracker", (QT[1], QT[0], QT[2]), (on_carrier(0, 42.39)[0], on_carrier(51.91 + QT[0] / 2, 0)[1], JACK_Z), "assumed", "carrier SPEC.md: plug with its wires turned", "", item="SparkFun PRT-17259 flexible Qwiic 100 mm", grams=0.8, kind=R, colour="#e8e2cf"),
    Row("GNSS patch", "tracker", PATCH, (-46.0, 0.0, 1.0), "assumed", "28 scaled from a photo, 8 a guess: measure it", "Passive: the Kit's own amplifier is behind its socket", item="Makerdiary nRF9151 Connect Kit", grams=15, ride="shell", colour="#e3b04b",
        shape=lambda: nosed(box(-PATCH[0] / 2, 0, .2, *PATCH))),
    Row("GNSS lead joint", "tracker", (8.0, 4.0, 4.0), JOINT, "assumed", "U.FL plug in a U.FL socket on 1.13 mm coax", "", grams=1, kind=R, ride=P, colour="#c9a24b"),
    Row("GNSS lead", "tracker", (45.0, 50.0, 6.0), (0, 0, 0), "assumed", "1.13 mm coax, 100 mm extension", "", kind=R, ride=P, colour="#22292c", shape=lambda: pipe(COAX, 1.2)),
    Row("LTE antenna", "tracker", LTE, (0, -58.0, 14.0), "assumed", "scaled from a photo", "Kit LTE socket", item="Makerdiary nRF9151 Connect Kit", grams=8, ride="shell", colour="#2a9d8f", shape=pods.lte),
    Row("SHT40", "tracker", (ADA, 17.78, 4.55), (SHT_AT[0] + ADA / 2, SHT_AT[1] + 8.89, SHT_Z), "maker", "Adafruit 4885 board file; Qwiic socket 2.95 high", "Kit 3.3 V, over Qwiic", item="Adafruit 4885 SHT40", grams=2, step=5, i2c=0x44, colour="#3f5fa8", shape=sht40),
    Row("SHT40 plug", "tracker", QT, (30.3, 43.4, SHT_Z + PCB), "assumed", "carrier SPEC.md: plug with its wires turned", "", kind=R, colour="#e8e2cf", shape=lambda: ports(sides=(1,)).translate((*SHT_AT, SHT_Z))),
    Row("spacers", "tracker", (ADA, 5.0, 5.0), (SHT_AT[0] + ADA / 2, SHT_AT[1] + 15.24, SHT_Z + PCB), "maker", "two stock 5 mm nylon spacers, 5 round", "", item="Internal mounts and insulation", grams=0.5, step=6, colour="#efece2",
        shape=lambda: add(pin(SHT_AT[0] + x, SHT_AT[1] + 15.24, SHT_Z + PCB, 5.0, 4.99) - pin(SHT_AT[0] + x, SHT_AT[1] + 15.24, 0, 2.5, 30) for x in (2.54, 22.86))),
    Row("solar INA228", "tracker", (ADA, 20.32, 10.1), (SOLAR_AT[0] + ADA / 2, SOLAR_AT[1] + 10.16, SOLAR_Z), "maker", "Adafruit 5832 board file and product page, terminal block on", "Kit 3.3 V, over Qwiic. It carries the current of both panels", item="Adafruit 5832 INA228", grams=3.3, step=7, i2c=0x41, colour="#2f6f8f", shape=solar_ina),
    Row("solar INA228 plugs", "tracker", (36.0, QT[1], QT[2]), (15, 40.9, SOLAR_Z + PCB), "assumed", "carrier SPEC.md: plug with its wires turned", "", item="SparkFun PRT-17259 flexible Qwiic 100 mm", grams=0.8, kind=R, colour="#e8e2cf", shape=lambda: ports().translate((*SOLAR_AT, SOLAR_Z))),
    Row("solar INA228 wires", "tracker", (9.6, 4.5, 4.0), (SOLAR_AT[0] + 12.65, SOLAR_AT[1] + 20.35 + 2.25, SOLAR_Z + 2.6), "assumed", "wires leaving the block and turning", "", kind=R, colour="#d9822b"),
    Row("battery INA228", "tracker", (20.32, ADA, 10.1), (PACK_INA_AT[0] + 10.16, PACK_INA_AT[1] + ADA / 2, PACK_INA_Z), "maker", "Adafruit 5832 board file and product page, terminal block on", "Kit 3.3 V, over Qwiic. It carries the battery current", item="Adafruit 5832 INA228", grams=3.3, step=5, i2c=0x40, colour="#2f6f8f", shape=pack_ina),
    Row("battery INA228 plugs", "tracker", (QT[1], 36.0, QT[2]), (PACK_INA_AT[0] + 8.89, 38.4, PACK_INA_Z + PCB), "assumed", "carrier SPEC.md: plug with its wires turned", "", item="SparkFun PRT-17259 flexible Qwiic 100 mm", grams=0.8, kind=R, colour="#e8e2cf", shape=lambda: turned(ports()).translate((*PACK_INA_AT, PACK_INA_Z))),
    Row("battery INA228 wires", "tracker", (3.58, 9.6, 3.6), (PACK_INA_AT[0] + 20.35 + 1.79, PACK_INA_AT[1] + 12.7, PACK_INA_Z + 2.6), "assumed", "wires leaving the block and turning", "", kind=R, colour="#d9822b"),
    Row("harness cores", "tracker", (37.0, 6.0, 8.0), (5, 23, 10.2), "assumed", "five cores to J13 and two to the battery INA228", "", item="Sealed A–B harness and panel leads", kind=R, colour="#d9822b", shape=lambda: rooms(WIRES_A)),
    Row("near panel plug", "tracker", (8.6, 11.0, 6.0), (-4.4, 50.9, 16.0), "assumed", "JST-PH 3 wire-to-wire pair, lying flat", "Near panel", item="Sealed A–B harness and panel leads", grams=1, kind=R, ride=P, colour="#e8e2cf"),
    Row("solar diodes", "tracker", (7.0, 12.0, 3.4), (-4.9, 30.6, 16.6), "assumed", "two 1N5819 in heat-shrink: DO-41 is 5.2 x 2.7 round", "In series with each panel's +", item="Sealed A–B harness and panel leads", grams=1, kind=R, colour="#22292c"),
    Row("microSD board", "tracker", (ADA, 22.86, 3.5), (CARD_AT[0] + ADA / 2, CARD_AT[1] + 11.43, CARD_Z), "maker", "Adafruit 4682 board file and product page", "Kit 3.3 V, soldered at its pin 40", item="Adafruit 4682 microSD SPI", grams=2, step=8, pins=(16, 17, 18, 19), colour="#1d2f4a", shape=card_board),
    Row("microSD card", "tracker", (11.0, 15.0, 1.0), (CARD_AT[0] + 12.7, CARD_TIP - 7.5, CARD_Z + 1.9), "maker", "SD Association microSD outline", "The microSD board", item="SanDisk High Endurance SDSQQNR-032G-GN6IA", grams=0.3, colour="#c4472f", shape=card),
    Row("microSD wires", "tracker", (18.0, 40.0, 4.0), (14, -8, 20), "assumed", "seven 30 AWG wires, about 60 mm", "", item="Module carrier and keyed headers", grams=2, kind=R, colour="#d9822b", shape=lambda: rooms(LOOM)),
    Row("panel A", "tracker", PANEL, (0, 0, TOP["tracker"] + BOND), "maker", "Voltaic P124 drawing R4G, largest", "It is a source", item="Voltaic P124, 6 V ETFE", grams=31.6, ride="shell", colour="#1d2f4a"),
    Row("vent A", "tracker", (12.0, 12.0, 0.35), (*at("tracker", VENT["tracker"]), FLOOR + .01), "assumed", "ePTFE sticker, 12 mm outside, 8 mm clear", "", item="Sealing and panel attachment", ride=P, colour="#22292c", shape=lambda: pin(*at("tracker", VENT["tracker"]), FLOOR + .01, 12, .35)),
    Row("cable A", "tracker", (24.8, CABLE, 13.0), (-34, pods.EXIT["tracker"], 2), "assumed", "8 cores in a jacket up to 6.2 round", "", item="Sealed A–B harness and panel leads", ride=P, colour="#d9822b", shape=lambda: swept("tracker", dot(0, 0, CABLE / 2), -POD_X / 2 - TAIL, -22)),
    # Osprey's second receiver, as 15A drew it. A starting point: the antenna, load switch and third INA228 are Osprey's to place.
    Row("MAX-M10S", "tracker", (30.48, 38.1, 6.0), (*on_carrier(45.55, 17.74), PLUGGED), "maker", "SparkFun GPS-18037 board file; heights are estimates: 4.6, and 6 at the jack", "Kit 3.3 V in 15A. Osprey owes it a switched supply", "O", "SparkFun GPS-18037 MAX-M10S breakout", 9, step=4, i2c=0x42, pins=(22, 23, 24, 26, 27), colour="#c8553d",
        shape=lambda: board(26.5, 2.5, 64.6, 32.98, PLUGGED + .01, PLUGGED + 4.6) + board(58.0, 13.7, 64.6, 21.8, PLUGGED + .01, BZ + MODULES)),
    Row("SMA adapter", "tracker", (9.2, 33.0, 9.2), (*pods.SMA_AT, pods.SMA_Z - 4.6), "maker", "Linx jack and Pasternack plug drawings; the longest case", "", "O", "Compact GNSS antenna and short SMA lead", 4, colour="#c9a24b", shape=pods.sma),
    # ---------------------------------------------------------------- battery pod
    Row("battery pack", "battery", PACK, (0, PACK_Y, pods.PACK_Z), "maker", "PKCELL drawing, largest. Adafruit lists 69 x 54 x 18", "It is the source", item="Adafruit 353, protected 1S 6600 mAh", grams=155, step=1, colour="#4f86c0", shape=pods.pack),
    Row("thermistor 1", "battery", (3.3, 31.4, 3.3), (-28.0, 0.8, 17), "maker", "Adafruit 372, 3.3 round bead", "75 uA from the charger's TS pin", item="Adafruit 372, 10 kΩ NTC", grams=1, step=2, colour="#22292c", shape=lambda: ntc(-1)),
    Row("thermistor 2", "battery", (3.3, 31.4, 3.3), (28.0, 0.8, 17), "maker", "Adafruit 372, 3.3 round bead", "Kit 3.3 V through 10 k, read on P0.20", item="Adafruit 372, 10 kΩ NTC", grams=1, step=2, pins=(20,), colour="#22292c", shape=lambda: ntc(1)),
    Row("fuse and harness plugs", "battery", SPARE, SPARE_AT, "assumed", "15A's room: battery and panel plugs, 2 A fuse, parked cue plug", "Battery", item="Sealed A–B harness and panel leads", grams=8, kind=R, step=3, colour="#e8e2cf"),
    Row("charge guard", "battery", GUARD, (GUARD_AT[0], -GUARD_AT[1], GUARD_Z), "assumed", "an allowance: no circuit exists", "Battery. In series with its +", item="Independent charge guard and power isolation", grams=10, step=6, colour="#c8553d",
        shape=lambda: ex(rr(GUARD[0], GUARD[1], 1.5).translate((GUARD_AT[0], -GUARD_AT[1])), GUARD_Z + .01, GUARD[2] - .01)),
    Row("panel B", "battery", PANEL, (0, 0, TOP["battery"] + BOND), "maker", "Voltaic P124 drawing R4G, largest", "It is a source", item="Voltaic P124, 6 V ETFE", grams=31.6, ride="shell", colour="#1d2f4a"),
    Row("vent B", "battery", (12.0, 12.0, 0.35), (*at("battery", VENT["battery"]), FLOOR + .01), "assumed", "ePTFE sticker, 12 mm outside, 8 mm clear", "", item="Sealing and panel attachment", ride=P, colour="#22292c", shape=lambda: pin(*at("battery", VENT["battery"]), FLOOR + .01, 12, .35)),
    Row("cable B", "battery", (24.8, CABLE, 13.0), (-34, pods.EXIT["battery"], 2), "assumed", "8 cores in a jacket up to 6.2 round", "", item="Sealed A–B harness and panel leads", ride=P, colour="#d9822b", shape=lambda: swept("battery", dot(0, 0, CABLE / 2), -POD_X / 2 - TAIL, -22)),
    # Swift's cue set, as 15A drew it.
    Row("buzzer", CUE, (ADA, ADA, 4.4), (bx, by, BUZZER_Z - 2.7), "maker", "SparkFun BOB-24474 board file", "Switched 3.3 V, core 6 of the harness", "S", "SparkFun BOB-24474 Qwiic buzzer", 2.85, step=4, i2c=0x34, colour="#b5382f",
        shape=lambda: box(bx, by, BUZZER_Z + .01, ADA, ADA, 1.6) + pods.can(CUE) - add(pin(bx + sx * 10.16, by + sy * 10.16, 0, 3.3, 20) for sx, sy in product((-1, 1), repeat=2))),
    Row("sound ring", CUE, (15.2, 17.8, 2.6), (*at(CUE, CAN), FLOOR + CUP_H), "assumed", "3 mm foam", "", "S", "Qwiic and motor leads, restraint", step=3, colour="#7d7f86", shape=lambda: ex(cup(CUE, CUP_WALL) - cup(CUE), FLOOR + CUP_H + .01, BUZZER_Z - FLOOR - CUP_H - .01)),
    Row("sound membrane", CUE, (12.0, 12.0, 0.35), (*at(CUE, PORT), FLOOR + .01), "assumed", "ePTFE sticker, 12 mm outside, 8 mm clear", "", "S", "Qwiic and motor leads, restraint", step=2, colour="#efece2", shape=lambda: pin(*at(CUE, PORT), FLOOR + .01, 12, .35)),
    Row("haptic driver", CUE, (25.8, 17.8, 4.6), (bx, by, HAPTIC_Z), "maker", "Adafruit 2305", "Switched 3.3 V, over Qwiic", "S", "Adafruit 2305 DRV2605L", 3, step=5, i2c=0x5A, colour="#3f5fa8"),
    Row("buzzer plugs", CUE, (39.4, 7.0, 3.1), (bx, by, BUZZER_Z - PLUG[2]), "assumed", "Qwiic plug with its wires turned", "", "S", "Qwiic and motor leads, restraint", kind=R, colour="#e8e2cf", shape=lambda: add(box(bx + sx * (12.7 + PLUG[0] / 2), by, BUZZER_Z - PLUG[2], PLUG[0], PLUG[1], PLUG[2]) for sx in (-1, 1))),
    Row("haptic plugs", CUE, (39.8, 7.0, 3.1), (bx, by, HAPTIC_Z + 1.5), "assumed", "Qwiic plug with its wires turned", "", "S", "Qwiic and motor leads, restraint", kind=R, colour="#e8e2cf", shape=lambda: add(box(bx + sx * (12.9 + PLUG[0] / 2), by, HAPTIC_Z + 1.5, PLUG[0], PLUG[1], PLUG[2]) for sx in (-1, 1))),
    Row("motor", CUE, (10.0, 10.0, 2.9), (*at(CUE, MOTOR), FLOOR + .01), "maker", "Adafruit 1201", "The haptic driver", "S", "Adafruit 1201 vibrating mini motor", 3, step=2, colour="#c9a24b", shape=lambda: pin(*at(CUE, MOTOR), FLOOR + .01, 10, 2.9)),
]

# Mass with no single place, g, all estimates.
SUNDRIES = {"tracker": {"lid and clamp screws, nuts, O-ring": 14, "M2 screws": 1, "tape and silicone": 3}, "battery": {"lid and clamp screws, nuts, O-ring": 14, "M2 screws, foam": 1}}

# Space with nothing in it on the common build, checked by verify.py. Centre x, y, lowest z, size x, y, z.
FREE = {
    "tracker": {"the GNSS receiver's place, above its empty sockets": (-13.7, -3.3, 18.3, 30.4, 37.8, 5.3),
                "under the receiver, between its sockets": (-11.0, -3.0, 10.5, 24.0, 28.0, 7.4),
                "along the wall behind the receiver": (-13.7, 32.8, 17.0, 9.2, 31.0, 7.2)},
    "battery": {"the cue place": (-7.0, -43.0, 7.4, 25.0, 23.0, 5.8),
                "beside the cue place, by the pack": (0, -26.0, 13.5, 40.0, 7.0, 8.0)},
}

# Components on the owner's list that are not carried, and what does their work. PROPOSED: the owner approved the list.
SUBSTITUTED = {
    "Adafruit 5580 MAX17048": "battery INA228 counts charge in and out; VBAT_SENSE on the carrier reads the voltage; MAX17260 on the carrier if it can be bought",
    "Adafruit 4755 BQ24074": "the same chip on the carrier (U1)",
    "Pololu 4012 U3V40F5": "not needed: BQ24074 OUT feeds the Kit's battery socket directly",
    "Pololu 2830 D24V10F3": "the Kit's 3.3 V pin (TPS63901, over 400 mA)",
    "PETG for Dimple 09D bench housings": "the platform's printed parts",
    "Adafruit 4255 M3 × 4 brass insert": "DIN 562 square nuts",
    "M3 × 6 stainless button screw": "M3 x 16 lid screws",
    "C cassette inert shims and retention": "the steel throat bar",
}
# On the list, on the collar, but not in a pod.
OUTSIDE = {"M3 × 10 or M3 × 12 stainless button screw": "pod clamps, M3 x 10", "Heritage 48 in blue cow neck strap": "the strap", "Release and closure prototype": "the strap: no design yet",
           "Weather-resistant identification": "the strap, away from the panels: no design yet"}
