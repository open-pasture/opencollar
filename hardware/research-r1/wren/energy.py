"""R1-02 Wren: where the energy goes, from makers' figures. Nothing here has been measured on a real board.

    python3 -I energy.py            prints every table; energy.txt is its saved output
    python -B energy.py --chart     also draws images/floor.png (needs matplotlib)

All currents are typical unless the high column is used. "maker" is a data sheet or the maker's own page, "calculated" follows
from makers' figures and our schematic, "assumed" is my judgement. High figures with no maker's maximum are assumed too. mAh are at the pack, 3.7 V.
"""
import math
from pathlib import Path
import sys

VBAT, VIO, BUCK = 3.7, 3.3, 0.90       # V, V, efficiency of the Kit's TPS63901: maker says over 90% from 10 uA up
USABLE = 5600.0                        # mAh of the 6600 down to 3.4 V: carrier SPEC.md section 9, assumed
SELF = 6600 * .02 / 30                 # mAh/day the pack loses by itself at 2% a month: assumed
DARK_C = 10.0                          # deg C at the pack, for the thermistor
NTC = 10e3 * math.exp(3950 * (1 / (DARK_C + 273.15) - 1 / 298.15))
LED = (VIO - 2.0) / 10e3 * 1e6         # uA: green LED, 2.0 V assumed, behind the 10 k on each Adafruit board file
pack = lambda ua, rail: ua * (VIO / VBAT / BUCK if rail == "3V3" else 1.0)
day = lambda ua: ua * 24 / 1000

# name, rail, awake uA, asleep uA, high asleep uA, label, how it goes off, source
LOADS = [
    ("nRF9151 asleep, modem in PSM", "BAT", 43100, 2.7, 4.0, "maker", "PSM, clock on, serial port shut", "Nordic product spec: PSM floor 2.7 uA, GNSS 43.1 mA"),
    ("Kit's other chips", "BAT", 2300, 4.6, 8.0, "calculated", "interface MCU firmware v3.0.0; Kit charger left as it is", "Makerdiary: whole Kit 6 uA in System OFF, less Nordic's 1.4. BQ25188 is 3 uA of it"),
    ("IMU chip, 12.5 Hz, gyro off", "3V3", 1200, 11, 32, "maker", "low-power mode, gyro powered down, wake-up on INT1", "ST DS13012: 11 uA, 32 at 52 Hz, 1.2 mA with gyro"),
    ("IMU board's regulator", "3V3", 53, 53, 80, "maker", "cannot: enable is tied to its input", "Diodes AP2112; Adafruit board file"),
    ("IMU board's light", "3V3", LED, LED, 200, "calculated", "cut its trace", "Adafruit board file: 10 k"),
    ("SHT40 chip", "3V3", 350, .08, 1, "maker", "sleeps by itself", "Sensirion SHT4x"),
    ("SHT40 board's regulator", "3V3", 53, 53, 80, "maker", "cannot: enable is tied to its input", "Diodes AP2112; Adafruit board file"),
    ("SHT40 board's light", "3V3", LED, LED, 200, "calculated", "cut its trace", "Adafruit board file: 10 k"),
    ("battery INA228 chip", "3V3", 640, 2.8, 5, "maker", "MODE = 0 over I2C", "TI SLYS021A"),
    ("battery INA228 light", "3V3", LED, LED, 200, "calculated", "cut its trace", "Adafruit board file: 10 k"),
    ("solar INA228 chip", "3V3", 640, 2.8, 5, "maker", "MODE = 0 over I2C", "TI SLYS021A"),
    ("solar INA228 light", "3V3", LED, LED, 200, "calculated", "cut its trace", "Adafruit board file: 10 k"),
    ("microSD card", "3V3", 100000, 350, 1000, "assumed", "sleeps by itself 5 ms after a command, clock stopped", "SanDisk's 2013 OEM manual v3.1. This card has no public sheet"),
    ("thermistor 2 divider", "3V3", 165, VIO / (10e3 + NTC) * 1e6, 165, "calculated", "cannot: 10 k from the card's 3.3 V", f"WIRING.csv, at {DARK_C:.0f} deg C"),
    ("cue-bus READY pull-up, R17", "3V3", 0, VIO / 10e3 * 1e6, 335, "calculated", "cannot: leave R17 off", "TI SCPS270B note 1: READY is held low while off. 10 k in carrier schematic.py"),
    ("cue-bus buffer TCA4307", "3V3", 2500, 10, 30, "maker", "EXT_EN low", "TI SCPS270B"),
    ("cue-bus switch TPS2553", "3V3", 100, .1, 1, "maker", "EXT_EN low", "TI TPS2553"),
    ("gauge MAX17260", "BAT", 15, 5.1, 12, "maker", "hibernates by itself under about 66 mA", "ADI UG6597: 5 uA. Awake and high figures assumed"),
    ("16 MB flash", "3V3", 20000, 1, 20, "maker", "power-down command B9h, else 10 uA", "Winbond W25Q128JV"),
    ("solar charger BQ24074", "BAT", 4.3, 4.3, 6.5, "maker", "nothing to do", "TI SLUS810N, no sun"),
    ("battery voltage divider", "BAT", 1.9, 1.9, 2.1, "calculated", "cannot: 2 M", "carrier SPEC.md"),
]
NAMES = [q[0] for q in LOADS]
LIGHTS = {n for n in NAMES if "light" in n}
CARD = {"microSD card", "thermistor 2 divider"}
R17 = {"cue-bus READY pull-up, R17"}
MONITORS = {"battery INA228 chip", "solar INA228 chip"}


def floor(off=(), on=(), high=False):
    """uA at the pack. off: loads removed. on: loads left awake."""
    return sum(pack(q[4] if high else q[3], q[1]) if q[0] not in on else pack(q[2], q[1]) for q in LOADS if q[0] not in off)


STATES = [
    ("Falcon's boards, monitors left running", (), MONITORS),
    ("firmware only", (), ()),
    ("WREN: firmware, 4 lights cut, R17 left off", LIGHTS | R17, ()),
    ("Wren with its card pulled out", LIGHTS | R17 | {"microSD card"}, ()),
    ("proposed: card and thermistor 2 on the switched rail", LIGHTS | R17 | CARD, ()),
    ("also SHT40 and solar INA228 on the switched bus", LIGHTS | R17 | CARD | {"SHT40 chip", "SHT40 board's regulator", "solar INA228 chip"}, ()),
]
WREN, PROPOSED = STATES[2], STATES[4]

# ---- work
GNSS = 43.1 + 4.0                      # mA: Nordic, plus the Kit's own amplifier, 4 assumed
CASES = {                              # hot fix s, fix after a gap s, uplink factor, farm signal factor
    "good": (1.3, 30.5, 1.0),          # Nordic's open-sky figures
    "expected": (5.0, 35.0, 2.0),      # assumed: a moving neck, a small tilted patch, weak LTE
    "poor": (15.0, 60.0, 6.0),         # assumed
}
TAU, DATA, TAIL = 95 / VBAT / 3.6, 120 * 1.0 / 3.6, 10 * 10.0 / 3.6     # uAh: Nordic 95 mJ at 23 dBm; 1 s sending at 120 mA; 10 s waiting at 10 mA, assumed
CONNECTED = 12.0                       # s per upload in connected mode, when GNSS cannot run: assumed
CARD_WRITE = 100 * 1.0 / 3.6 * VIO / VBAT / BUCK                        # uAh: SanDisk 100 mA for 1 s, the second is assumed
MCU = 3.0 * 0.1                        # mAh/day: 3 mA for 6 min a day, assumed


def work(moving_h, every_min, still_fixes, uploads, case="expected"):
    """mAh/day by job. Orbits go stale, so one long fix for every 2 h of movement, and at least one a day."""
    hot, long, radio = CASES[case]
    fixes = moving_h * 60 / every_min + still_fixes
    stale = max(1, moving_h / 2)
    secs = fixes * hot + stale * long
    own = (secs + uploads * CONNECTED) / 3600 * pack(640, "3V3") / 1000
    return {"GNSS": GNSS * secs / 3600, "LTE": uploads * (TAU + DATA + TAIL) * radio / 1000, "card": uploads * CARD_WRITE / 1000,
            "MCU": MCU, "INA228 on during events": own}


SCHEDULES = [                          # moving h, minutes between fixes while moving, fixes while still, uploads a day
    ("quiet: 1 fix an hour, 2 uploads", 10, 60, 0, 2),
    ("WREN: every 5 min when moving, 1 an hour when still, 8 uploads", 10, 5, 14, 8),
    ("close: every minute when moving, 24 uploads", 10, 1, 14, 24),
]
# mAh a day into the pack on 21 December, both panels, platform/cad/study.py table 5. Calculated there, no shade or cold.
SUN = {"37 N, middle neck, clear": 924, "37 N, middle neck, overcast": 830, "46 N, small neck, overcast": 435}
FIELD = 0.3                            # shade, hair, lying down, charging held in the cold: assumed


def rows(title, head, body):
    body = [[f"{v:.1f}" if isinstance(v, float) else str(v) for v in r] for r in body]
    wide = [max(len(r[k]) for r in [head, *body]) for k in range(len(head))]
    print("\n" + title)
    for r in [head, *body]:
        print("  " + "  ".join(v.ljust(w) if k == 0 or not v.replace(".", "").replace("-", "").isdigit() else v.rjust(w) for k, (v, w) in enumerate(zip(r, wide))).rstrip())


def main():
    print("R1-02 WREN energy. Not measured. Pack side, 3.7 V.")
    rows("1. Each load asleep", ["load", "rail", "awake uA", "asleep uA", "asleep mAh/day", "label", "how it goes off", "source"],
         [[n, r, f"{a:.0f}", f"{s:.1f}", f"{day(pack(s, r)):.2f}", lab, how, src] for n, r, a, s, _, lab, how, src in LOADS])
    rows("2. Sleep floor: typical, and with every load at its high figure", ["state", "uA", "mAh/day", "high mAh/day"],
         [[n, f"{floor(o, k):.0f}", day(floor(o, k)), day(floor(o, k, True))] for n, o, k in STATES])
    print("  Faults on top of any of these, mAh/day:")
    print(f"    Kit left awake after a USB session, interface MCU firmware v2.0.0: {day(2300):.0f}  (maker's pull request 19: 2 mA and a 0.3 mA light)")
    print(f"    serial port left listening: {day(628 - 2.8):.0f}  (Qoitech on Nordic's own board: 628 against 2.8 uA)")
    print(f"    motion pin on the edge detector instead of the port event: {day(18 - 1.8):.1f}, or {day(600 - 1.8):.0f} in constant-latency mode  (Nordic)")
    print(f"    charge guard: unknown, no circuit. Each 100 uA is {day(100):.1f}")

    body = []
    for name, *s in SCHEDULES:
        w = work(*s)
        for state in (WREN, PROPOSED):
            f = day(floor(state[1], state[2]))
            total = f + sum(w.values())
            lo, hi = (day(floor(state[1], state[2], c == "poor")) + sum(work(*s, c).values()) for c in ("good", "poor"))
            body.append([name if state is WREN else "   same, card on the switched rail", f, w["GNSS"], w["LTE"], w["card"] + w["MCU"] + w["INA228 on during events"], total, f"{lo:.0f} to {hi:.0f}", f"{f / total:.0%}", f"{USABLE / (total + SELF):.0f}"])
    rows(f"3. Schedules, mAh/day. Days without sun: {USABLE:.0f} mAh, less {SELF:.1f} mAh/day the pack loses itself", ["schedule", "floor", "GNSS", "LTE", "other", "total", "good to poor", "floor share", "days without sun"], body)
    print(f"  One hot fix {GNSS * CASES['expected'][0] / 3.6:.0f} uAh, one long fix {GNSS * CASES['expected'][1] / 3.6:.0f}, one upload {(TAU + DATA + TAIL) * 2:.0f}. Nordic's own fix every 2 min with assistance: {0.5 * 24 / 720 * 1000:.0f} uAh each, LTE included.")

    idle = day(floor((), MONITORS))
    imu, lte = day(pack(1200 - 11, "3V3")), 288 * (TAU + DATA + TAIL) * 2 / 1000
    print("\n4. Falcon with the same sums, for comparison")
    for h in (4, 24):
        total = idle + imu + lte + GNSS * h
        print(f"  {h:2d} h a day at 1 Hz: idle {idle:.0f}, gyro and accelerometer {imu:.0f}, 288 uploads {lte:.0f}, GNSS {GNSS * h:.0f}, total {total:.0f} mAh/day, {USABLE / (total + SELF):.0f} days without sun")

    w = {n: day(floor(WREN[1], WREN[2])) + sum(work(*s).values()) for n, *s in SCHEDULES}
    main_, close = list(w.values())[1:]
    rows(f"5. Winter sun, 21 December. Field factor {FIELD} is assumed", ["place", "harvest mAh/day", "times factor", "Wren uses it x over", "close schedule x over", "factor Wren breaks even at"],
         [[k, v, v * FIELD, v * FIELD / main_, v * FIELD / close, f"{main_ / v:.0%}"] for k, v in SUN.items()])

    shunt, lsb = 0.015, 78.125e-9
    noise = 81.92e-3 / 2 ** 18.7
    own = pack(640, "3V3")
    print("\n6. Can the battery INA228 see the floor? 15 mOhm shunt, 41 mV range")
    print(f"  step {lsb / shunt * 1e6:.1f} uA; offset {0.3e-6 / shunt * 1e6:.0f} uA typical, {1e-6 / shunt * 1e6:.0f} at most, {day(1e-6 / shunt * 1e6):.1f} mAh/day; drift over 30 deg C {30 * 10e-9 / shunt * 1e6:.0f} uA at most; noise {noise / shunt * 1e6:.0f} uA peak to peak averaged over 4 s")
    fw = floor(WREN[1], WREN[2])
    print(f"  Wren's floor is {fw:.0f} uA, so the offset is {1e-6 / shunt * 1e6 / fw:.0%} of it at most, and {30 * 10e-9 / shunt * 1e6 / fw:.0%} once zeroed on the bench. But looking adds {own:.0f} uA of its own, {day(own):.0f} mAh/day, and that is 640 typical, 750 at most, on its rail")
    fp = floor(PROPOSED[1], PROPOSED[2])
    print(f"  With the card switched the floor is {fp:.0f} uA and the raw offset is {1e-6 / shunt * 1e6 / fp:.0%} of it")
    print(f"  MAX17260: step {1.5625 / .010:.0f} uA on 10 mOhm, and one reading every 5.6 s while it hibernates, so it can miss a 1 s LTE burst")

    print("\n7. GNSS time lost to LTE. Same radio; none while connected")
    for n, u in (("Falcon, 288 uploads", 288), ("Wren, 8 uploads", 8)):
        print(f"  {n}: {u * CONNECTED / 60:.1f} min a day, {u * CONNECTED / 864:.2f}%")
    assert abs(sum(day(pack(q[3], q[1])) for q in LOADS) - day(floor())) < 1e-9
    if "--chart" in sys.argv:
        chart()


def chart():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    small = 1.0
    kept = [(q[0], day(pack(q[3], q[1]))) for q in LOADS if q[0] not in WREN[1]]
    gone = [(q[0], day(pack(q[3], q[1]))) for q in LOADS if q[0] in WREN[1]]
    fold = lambda s: sorted([(n, v) for n, v in s if v >= small], key=lambda q: -q[1])
    rest = [v for n, v in kept if v < small]
    bars = [(n, v, True) for n, v in fold(kept)] + [(f"{len(rest)} smaller loads together", sum(rest), True)] + [("4 board lights", sum(v for n, v in gone if "light" in n), False), ("READY pull-up, R17", sum(v for n, v in gone if "R17" in n), False),
             ("both INA228 chips, running", 2 * day(pack(640, "3V3")), False)]
    ink, soft, on, off = "#0b0b0b", "#52514e", "#2a78d6", "#c3c2b7"
    fig, ax = plt.subplots(figsize=(11, 5.4), dpi=150, facecolor="#fcfcfb")
    ax.set_facecolor("#fcfcfb")
    y = [k + (.8 if not keep else 0) for k, (_, _, keep) in enumerate(bars)]
    ax.barh(y, [v for _, v, _ in bars], height=.56, color=[on if k else off for *_, k in bars])
    for q, (n, v, _) in zip(y, bars):
        ax.text(v + .3, q, f"{v:.1f}", va="center", color=ink, fontsize=11)
    ax.set_yticks(y, [n for n, *_ in bars], color=ink, fontsize=11)
    ax.invert_yaxis()
    ax.set_xlim(0, 34)
    split = y[sum(k for *_, k in bars) - 1] + .9
    ax.text(33.8, y[0], f"Left asleep on Wren: {sum(v for _, v, k in bars if k):.0f} mAh a day", ha="right", va="center", color=ink, fontsize=12, weight="bold")
    ax.text(33.8, split + .5, f"Removed: {sum(v for _, v, k in bars if not k):.0f} mAh a day", ha="right", va="center", color=soft, fontsize=12, weight="bold")
    ax.axhline(split, color="#e1e0d9", lw=1)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(length=0)
    ax.set_xticks([])
    fig.suptitle("The microSD card sets Wren's sleep floor", x=.02, ha="left", color=ink, fontsize=15, weight="bold")
    fig.text(.02, .02, "mAh a day at the pack, typical. From makers' data sheets and board files, not measured. Charge guard not included: it has no circuit yet.", color=soft, fontsize=9.5)
    fig.tight_layout(rect=(0, .05, 1, .96))
    out = Path(__file__).resolve().parent / "images" / "floor.png"
    fig.savefig(out, facecolor=fig.get_facecolor())
    print(f"\nwrote images/{out.name}")


if __name__ == "__main__":
    main()
