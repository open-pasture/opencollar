"""Swift's own checks, beyond the platform's verify.py. Exits 1 if one fails.

    cd ../platform && ~/pannier-venv/bin/python -B ../swift/check.py

Two kinds: shapes on the drawing, and the timeout's logic as a model. Neither is a test of a real part.
"""
import math
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
os.environ["R1_COLLAR"] = str(HERE / "collar.py")
sys.path[:0] = [str(HERE.parent / "platform" / "cad"), str(HERE)]
import balance as bal                                             # noqa: E402
import collar                                                     # noqa: E402
import pods                                                       # noqa: E402
from shape import add, box, dot, ex, lift, pin                    # noqa: E402
from spec import POD_AT, RIDE, STRAP_T, STRAP_Y                   # noqa: E402

bad = []


def ok(name, good, detail=""):
    print(("PASS " if good else "FAIL ") + name + (f"  {detail}" if detail != "" else ""))
    if not good:
        bad.append(name)


def hits(s, others):
    return [k for k, q in others.items() if (s ^ q).volume() > 1e-3]


lid = {r.name for r in pods.table("battery") if r.ride == "shell"}
things = {k: v for k, v in pods.contents("battery").items() if k not in lid}
base = pods.PARTS["BatteryBase"][0]
only = lambda *names: {k: v for k, v in things.items() if k not in names}

print("--- the board")
pcb = collar.pcb()
stops = [box(x, y, collar.Z0, l, 1.0 + 1e-3, 12 - collar.Z0).translate((0, -1.5, 0)) for x, y, l, w in pods.STOPS if y < 0 and l > w]
face = sum((s ^ pcb.translate((0, 1.0, 0))).volume() for s in stops)
gap = pcb.min_gap(base, 5)
ok("1.0 mm foam tape fills the gap to both printed stops", abs(gap - 1.0) < .02 and face > 0, f"gap {gap:.2f}, {2 * 8 * (12 - collar.Z0):.0f} mm2 of tape")
ok("board lifts out with the charge guard and cue boards in place", not hits(lift(things["cue timeout board"], 30), {**only("cue timeout board", "harness cue plug, in LIVE", "red blank plug, in PARK", "cue lead plug", "cue lead"), "base": base}))
for k in ("harness cue plug, in LIVE", "red blank plug, in PARK", "cue lead plug"):
    ok(f"{k}: pulls straight up with only the lid off", not hits(lift(things[k], 30), {**only(k), "base": base}))
ok("nothing shuts on the re-arm button", collar.LOW + .5 < pods.ROOF_Z["battery"] - 2, f"{pods.ROOF_Z['battery'] - collar.LOW - .5:.1f} mm from button to lid")
up = lambda k: hits(lift(things[k], 30), only(k))
ok("cue boards come out only after the charge guard", "charge guard" in up("buzzer") and "charge guard" in up("haptic driver"), "four M2 screws and its battery leads")

print("--- sound holes")
x, y = pods.at("battery", pods.PORT)
holes = add(pin(x + (k > 0) * pods.SOUND[1] * math.cos(k * math.pi / 3), y + (k > 0) * pods.SOUND[1] * math.sin(k * math.pi / 3), -1, pods.SOUND[0], pods.SKIN + 2) for k in range(7))
drilled = base - holes
through = drilled.slice(.3) ^ dot(x, y, 4)
ok("drilling through leaves one solid base and seven open holes", len(drilled.decompose()) == 1 and abs(math.pi * 16 - through.area() - 7 * math.pi * .9 ** 2) < .2, f"{7 * math.pi * .81:.1f} mm2 open, {pods.SOUND[1] - pods.SOUND[0]:.1f} mm of plastic between holes")
land = (dot(x, y, 6) - dot(x, y, 4))
ok("sticker's glue ring lies on flat solid floor, before and after drilling", all((land - b.slice(pods.FLOOR - .02)).area() < .05 and (land ^ b.slice(pods.FLOOR + .05)).area() < .05 for b in (base, drilled)), "8 to 12 mm round, holes end 0.5 mm inside it")
vise = pin(x, y, 32, 12, 60) + add(pin(x + (k > 0) * 2.6 * math.cos(k * math.pi / 3), y + (k > 0) * 2.6 * math.sin(k * math.pi / 3), -2, 1.8, 40) for k in range(7))
ok("a pin vise with 30 mm of 1.8 mm bit reaches every hole from inside the bare base", (vise ^ base).volume() < 7 * math.pi * .81 * pods.SKIN * 1.1, f"cuts only the {pods.SKIN} mm skins")
saddle = STRAP_Y["battery"] - 69 / 2
ok("holes are clear of the strap and saddle", y + 3.5 < saddle, f"{saddle - y - 3.5:.0f} mm from the saddle's edge")
hide = [bal.Neck(g).gap(POD_AT, r) + RIDE + STRAP_T for g in bal.NECKS.values() for r in (x - 3.5, x + 3.5)]
print(f"     holes face the hide from {min(hide):.0f} to {max(hide):.0f} mm away, before hair")

print("--- motor")
m = things["motor"]
print(f"     motor to pack {m.min_gap(things['battery pack'], 20):.1f} mm, to thermistor 1 {m.min_gap(things['thermistor 1'], 90):.0f}, to thermistor 2 {m.min_gap(things['thermistor 2'], 90):.0f}")
ok("motor lies flat on the floor, not on a clamp post", m.min_gap(base, 5) <= .02 and (m.translate((0, 0, -.2)) ^ base).volume() > .9 * math.pi * 25 * .19)

print("--- the timeout's logic, a model")
LIMIT = {"a stuck tone after a crossing": 10.0, "a warning run": 20.0}             # outside_max_ms and max_active_ms, firmware/src/main.c
RSET = 221e3
CAP = 2 ** 21 * 1e-6 * RSET / 50e3                                # LTC6994, longest divider
SLOW = CAP * (1 + .023 + .01)
ok("slowest board cuts power inside the shorter firmware limit", SLOW < min(LIMIT.values()), f"{CAP:.1f} s nominal, {CAP * .967:.1f} to {SLOW:.1f} with a 2.3% timer and a 1% resistor")


class Board:
    """Q is 'armed'. Clear always wins over the button. Clear is low when the battery feed is low, for 0.2 s after it returns, or when overtime is reached."""

    def __init__(self, dead_timer=False):
        self.q, self.t, self.up, self.pulse, self.old, self.dead = False, 0.0, 0.0, 0.0, False, dead_timer

    def step(self, dt, pink=False, button=False, battery=True):
        self.up = self.up + dt if battery else 0.0
        self.t = self.t + dt if pink and battery else 0.0
        self.pulse = .01 if button and not self.old and battery else max(0, self.pulse - dt)          # one pulse per press
        self.old = button
        clear = self.up < .2 or (self.t >= CAP and not self.dead)
        self.q = (self.q or self.pulse > 0) and not clear and battery
        return self.q and pink


def run(b, seconds, dt=.01, **k):
    return sum(b.step(dt, **k) * dt for _ in range(round(seconds / dt)))


def ready(**k):
    b = Board(**k)
    run(b, 1), run(b, .3, button=True), run(b, 1)
    return b


b = Board()
ok("a new board is locked", run(b, 5, pink=True) == 0)
b = ready()
on = run(b, 60, pink=True)
ok("pink stuck on: power is cut and stays cut", abs(on - CAP) < .05 and not b.q, f"{on:.1f} s")
ok("a Kit reset after that does not unlock it", run(b, 1) + run(b, 5, pink=True) == 0)
run(b, 1), run(b, .3, button=True), run(b, 1)
ok("the button unlocks it", run(b, .5, pink=True) > .4)
b = ready()
on = sum(run(b, .5, pink=True) + run(b, .5) for _ in range(20))
ok("20 s of warning beeps, 0.5 s of power each, does not trip it", b.q and on > 9.9)
b = ready()
run(b, 2, battery=False)
ok("losing the battery locks it", run(b, 1) + run(b, 5, pink=True) == 0)
b = Board()
run(b, 1, button=True)
run(b, 60, pink=True, button=True)
ok("a jammed button cannot hold it unlocked", run(b, 5, pink=True, button=True) == 0)
b = ready()
on = sum(run(b, 9, pink=True) + run(b, .1) for _ in range(20))
print(f"     NOT stopped: firmware that drops power for 0.1 s every 9 s gets {on:.0f} s of cue power in {20 * 9.1:.0f}")
print(f"     NOT stopped: with a dead timer, a stuck pink core gives {run(ready(dead_timer=True), 60, pink=True):.0f} s in 60")

print("--- cue bus with the cue rail off and the pink core on")
print(f"     without the two bus transistors, the 4.7 k pull-ups can push {2 * 3.3 / 4.7:.1f} mA into the dead boards at 0 V and {2 * (3.3 - 1.8) / 4.7:.1f} mA at 1.8 V, where the buzzer's ATtiny84 can start")
print("PASS all Swift checks" if not bad else "FAILED: " + "; ".join(bad))
sys.exit(bool(bad))
