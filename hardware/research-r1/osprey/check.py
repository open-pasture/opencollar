"""Osprey's own checks, on top of the platform's: the second nose, the receiver module, the leads, and the antenna table.

    cd ../platform
    python -B ../osprey/check.py ../osprey/collar.py [--images]

Exits 1 if one fails. Writes antennas.csv beside this file. Geometry only: no signal was simulated or measured.
"""
import csv
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "platform" / "cad"))

import numpy as np

import assembly
import balance as bal
import build
import loadout
import parts
import pods
from shape import M, bed, box, lift, tm
from spec import POD_AT, POD_X, POD_Y, RIDE, STRAP_T

me = loadout._mod
failures = []


def ok(name, good, detail=""):
    print(("PASS " if good else "FAIL ") + name + (f"  {detail}" if detail != "" else ""))
    if not good:
        failures.append(name)


overlap = lambda a, b: (a ^ b).volume()
length = lambda q: sum(math.dist(a, b) for a, b in zip(q, q[1:]))
rows = {r.name: r for r in pods.table("tracker")}
T = {k: r.solid() for k, r in rows.items()}
lid, base = pods.PARTS["TrackerShell"][0], pods.PARTS["TrackerBase"][0]
one, two, lte = T["GNSS patch"], T["second GNSS patch"], T["LTE antenna"]
mid = lambda s: np.array([(s.bounding_box()[i] + s.bounding_box()[i + 3]) / 2 for i in range(3)])


def view(neck, eye, face, pod="tracker", longer=0.0, low=10.0, wide=80.0, n=20000):
    """assembly.patch_view for an antenna anywhere on either pod: eye and face in that pod's frame. longer: mm added to that pod's +Y end."""
    z = np.sin(np.radians(low)) + (np.arange(n) + .5) / n * (1 - np.sin(np.radians(low)))
    a = np.arange(n) * np.pi * (3 - 5 ** .5)
    rays = np.c_[np.sqrt(1 - z * z) * np.cos(a), np.sqrt(1 - z * z) * np.sin(a), z]
    frame = {}
    for p, (side, _) in assembly.POD_TURN.items():
        x, h, tilt, _ = (float(v) for v in neck.at(POD_AT, RIDE + STRAP_T))
        c, s = np.cos(np.radians(tilt)), np.sin(np.radians(tilt))
        frame[p] = np.array([[side * c, 0, -s], [0, side, 0], [side * s, 0, c]]), np.array([side * x, 0, h])
    axes, at = frame[pod]
    eye, face = at + np.asarray(eye) @ axes, np.asarray(face) @ axes
    hidden = np.zeros(n, bool)
    for p, (axes, at) in frame.items():
        more = longer if p == pod else 0.0
        half = np.array([POD_X, POD_Y + more, pods.HEIGHT[p]]) / 2
        q, d = axes @ (eye - at) - [0, more / 2, pods.HEIGHT[p] / 2], rays @ axes.T
        with np.errstate(divide="ignore"):
            t = np.sort([(-half - q) / d, (half - q) / d], axis=0)
        hidden |= t[1].min(1) > np.maximum(t[0].max(1), 0) + 1e-6
    return float(np.degrees(np.arccos(face[2]))), float((~hidden & (rays @ face > np.cos(np.radians(wide)))).mean())


SLOPE = np.radians(pods.NOSE_A)
FACE = np.array([-np.sin(SLOPE), 0, np.cos(SLOPE)])
front = lambda c: c + FACE * me.PATCH[2] / 2
necks = {k: bal.Neck(g) for k, g in bal.NECKS.items()}

print("--- the two noses")
away = lambda s, d: s.translate((-d * math.cos(SLOPE), 0, -d * math.sin(SLOPE)))
ok("the second antenna slides in from below", max(overlap(away(two, d), lid) for d in range(0, 40, 2)) < 1e-3)
held = [overlap(q, lid) for q in (two.translate((0, 0, 1)), two.translate((0, 1, 0)), two.translate((0, -1, 0)), two.translate((1.2, 0, 0)), away(two, -1))]
ok("its slot stops it every way but back out", min(held) > 5, ", ".join(f"{v:.0f}" for v in held) + " mm3 in the way of 1 mm")
bump = pods.nosed(M.cylinder(.6, 1.5).translate((-12.7 - 2.5, 0, .2 + 6.9 + .4)))
ok("the solder bump on its face has air, at its thickest", overlap(bump, lid) < 1e-3 and overlap(me.second(bump), lid) < 1e-3)
wall = me.second(pods.slot(0, False)).min_gap(pods.slot(0, False), 9)
ok("wall between the two slots", wall >= 1.2, f"{wall:.2f} mm")
usb = parts.kit()
near = me.second(pods.slot()).min_gap(usb, 9), lid.min_gap(usb, 9)
ok("the Kit's USB socket clears the second slot", near[0] >= 1.2 and near[1] >= .3, f"{near[0]:.2f} to the slot, {near[1]:.2f} to the lid")
twin = me.double_nose()
b = twin.bounding_box()
print(f"     the double nose stands {-POD_X / 2 - b[0]:.1f} mm out and is {b[4] - b[1]:.1f} wide. Falcon's: 21.5 and 31.4")
for k, n in necks.items():
    s = assembly.place(n, twin, POD_AT, RIDE + STRAP_T)
    room = {q: min(s.min_gap(x, 60) for name, x in assembly.collar(n.girth, bought=False) if name == q) for q in ("strap", "neoprene", "Bridge", "BootTracker", "BatteryShell")}
    room["hide"] = s.min_gap(assembly.neck_solid(n, 400, 0), 60)
    ok(f"{k} neck: the double nose touches nothing", min(room.values()) >= 1.5, ", ".join(f"{q} {v:.1f}" for q, v in room.items()) + " mm away")

print("--- fairness of the two places")
far = [math.dist(mid(s), mid(lte)) for s in (one, two)]
ok("both antennas are 80 mm or more from the LTE antenna, and equally far", min(far) >= 80 and abs(far[0] - far[1]) <= 1, f"{far[0]:.1f} and {far[1]:.1f} mm middle to middle, nearest points {one.min_gap(lte, 200):.0f} and {two.min_gap(lte, 200):.0f}")
for k, n in necks.items():
    a, c = (view(n, front(mid(s)), FACE) for s in (one, two))
    old = assembly.patch_view(n)
    ok(f"{k} neck: same tilt and same sky", abs(a[0] - c[0]) < .1 and abs(a[1] - c[1]) < .01 and min(a[1], c[1]) >= .9, f"{a[0]:.0f} deg and {a[1]:.1%}; {c[0]:.0f} deg and {c[1]:.1%}. The platform's own function gives {old[1]:.1%}")

print("--- leads, shortest lead 97")
EDGE = pods.NOSE_AT[0]
hole = [(EDGE, 0, 22.9), (EDGE, me.SECOND_Y, 22.9)]             # upper edge of each antenna, where its lead starts
end_m, end_k = me.LEAD_M10[-1], parts.GPS_JACK
runs = {"nose 1 to MAX-M10S": length([hole[0], *me.LEAD_M10]), "nose 2 to Kit": length([hole[1], *me.LEAD_KIT, end_k]),
        "swapped, nose 1 to Kit": length([hole[0], (-29, -4, 23.6), end_k]), "swapped, nose 2 to MAX-M10S": length([hole[1], (-28, -10, 23.6), *me.LEAD_M10[3:]])}
swing = max(math.dist((x, z), (-38 + math.cos(t) * (x + 38) - math.sin(t) * (z - 11), 11 + math.sin(t) * (x + 38) + math.cos(t) * (z - 11))) for x, z in [(EDGE, 22.9)] for t in np.radians(range(0, 61, 5)))
for k, v in runs.items():
    ok(f"{k}: reaches with the lid swung open 60 degrees on its ridge edge", 97 - v >= swing, f"{v:.0f} mm run, {97 - v:.0f} spare, the swing takes {swing:.0f}")
ok("the LTE lead reaches", length([me.LTE_JACK, *me.LEAD_LTE]) <= 45, f"{length([me.LTE_JACK, *me.LEAD_LTE]):.0f} of about 49 mm")
ok("the Qwiic cable to the receiver module reaches", length(me.FEED) <= 90, f"{length(me.FEED):.0f} of 100 mm")

print("--- the receiver module")
module = T["MAX-M10S"] + T["receiver INA228"] + T["receiver INA228 plug"] + T["receiver module wires"]
bad = [(k, round(v, 2)) for k, x in T.items() if k not in ("MAX-M10S", "receiver INA228", "receiver INA228 plug", "receiver module wires", "receiver feed", "GNSS lead", "GNSS lead joint", "second GNSS lead", "spare lead", "SMA adapter") and rows[k].ride != "shell"
       and (v := overlap(lift(module, 30), x)) > 1e-3]
ok("it lifts out in one piece with the Kit, the IMU and the sensors left in", not bad, bad or "leads and adapter off first")
gap = T["receiver INA228"].min_gap(T["carrier parts"], 9)
ok("air between the hanging INA228 and the carrier", gap >= .5, f"{gap:.2f} to a socket, {T['receiver INA228'].bounding_box()[2] - parts.BZ - 3.1:.2f} over the low parts")

posts = {f"standoff {k + 1}": pods.pin(*pods.on_carrier(*q), parts.BZ + .01, d, 10.98) for k, (q, d) in enumerate([((62.06, 5.04), 6.4), ((62.06, 30.44), 6.4), ((28.96, 48.74), 4.6), ((49.28, 48.74), 4.6)])}
bad = [(a, k, round(v, 2)) for a, q in posts.items() for k, x in T.items() if k != "carrier parts" and (v := overlap(q, x)) > 1e-3]
ok("the four metal standoffs, which the platform's table leaves out, touch no part or wire", not bad, bad or f"nearest {min(q.min_gap(x, 9) for q in posts.values() for k, x in T.items() if rows[k].item == me.SW):.2f} mm to the module's wires")
sides = {"J2": pods.on_carrier(0, 33.5)[0] - pods.on_carrier(0, 32.98)[0], "J4": pods.on_carrier(0, 2.5)[0] + POD_X / 2 - pods.RING}
print(f"     why no plug goes in the MAX-M10S's own Qwiic sockets: J2 opens {sides['J2']:.1f} mm from the IMU board, J4 {sides['J4']:.1f} from the lid's rim. A plug takes {pods.QT[0]}")

print("--- one printed part differs")
diff = []
for k, (s, _, flip) in {**build.PARTS}.items():
    mine, common = (tm.load(d / "stl" / (k + ".stl")) for d in (HERE, loadout.PLATFORM))
    x, y = (M(__import__("manifold3d").Mesh(a.vertices.astype("f"), a.faces.astype("uint32"))) for a in (mine, common))
    if (x - y).volume() + (y - x).volume() > 1:
        diff.append(k)
grams = [tm.load(d / "stl" / "TrackerShell.stl").volume * .00127 for d in (HERE, loadout.PLATFORM)]
ok("only TrackerShell differs from the common set", diff == ["TrackerShell"], f"{', '.join(diff)}; {grams[0]:.1f} g solid against {grams[1]:.1f}, ribs included")

print("--- places for the second antenna")
nose1 = mid(one)
end_wall, low_wall = mid(pods.lte()), mid(lte)
jack = np.array([pods.SMA_AT[0], pods.SMA_AT[1] + 33, pods.SMA_Z])
patch = lambda dx, y: mid(pods.nosed(box(-me.PATCH[0] / 2, y, .2, *me.PATCH)).translate((dx, 0, 0)))
end = patch(42.0, POD_Y / 2 + 1.7 + me.PATCH[1] / 2)
flat = np.array([0, POD_Y / 2 + 1.7 + me.PATCH[1] / 2, pods.HEIGHT["tracker"] - 3.6])
UP = np.array([0, 0, 1.0])
n = necks["middle"]
world = lambda c, p: mid(assembly.place(n, M.sphere(.5, 12).translate(tuple(map(float, c))), assembly.POD_TURN[p][0] * POD_AT, RIDE + STRAP_T, assembly.POD_TURN[p][1]))
places = [
    ("1. Double nose, LTE sticker on the lower wall (pick)", "tracker", mid(two), FACE, 0, low_wall, "nose 56.2 wide, 22.3 out; pod the same", "one more lead hole, same as the first", "one wide smooth step at the ridge"),
    ("1a. Same, LTE sticker left on the end wall", "tracker", mid(two), FACE, 0, end_wall, "as 1", "as 1", "as 1"),
    ("2. Separate second nose, 5 mm gap", "tracker", patch(0, -33.8), FACE, 0, low_wall, "two noses, 28.8 wide each; pod the same", "as 1", "two noses with a gap that can hook wire"),
    ("3. Nose on the battery pod", "battery", patch(0, 0), FACE, 0, end_wall, "a 28.8 nose there; pod the same", "coax through both boots: boot, bridge and both bases change", "nose on both sides, and a cut nape cable loses the antenna"),
    ("4. Nose on the tracker's free end", "tracker", end, FACE, 0, end_wall, "28.5 longer there; pod 124 to 152.5", "as 1", "sticks out along the neck, half the pod's width"),
    ("5. Flat beside the panel", "tracker", flat, UP, 28.5, end_wall, "pod 124 to 152.5", "inside the seal, but new base, lid and O-ring", "none added"),
]
table = []
for name, pod, c, face, more, sticker, size, seal, snag in places:
    seen = [view(q, front(c) if face is FACE else c + UP * 4, face, pod, more) for q in necks.values()]
    if pod == "tracker":
        d_lte, d_one, run = math.dist(c, sticker), math.dist(c, nose1), math.dist(c, jack)
    else:
        d_lte, d_one = (float(np.linalg.norm(world(c, pod) - world(q, "tracker"))) for q in (sticker, nose1))
        run = 113 + 2 * 25 + math.dist((-22, pods.EXIT["tracker"], 11), jack)       # nape cable, both boots, then to the plug: est
    table.append([name, " / ".join(f"{t:.0f}" for t, _ in seen), " / ".join(f"{v:.0%}" for _, v in seen), round(d_lte), round(d_one), size, "none", round(run), seal, snag])
head = ["place", "tilt off straight up, deg (small / middle / large neck)", "sky seen above 10 deg", "to LTE, mm", "to the first patch, mm", "size", "edge lift change", "straight run to the MAX-M10S plug, mm", "sealing", "catch risk"]
with open(HERE / "antennas.csv", "w", newline="") as f:
    csv.writer(f, lineterminator="\n").writerows([head, *table])
for r in table:
    print("     " + " | ".join(map(str, r)))

if "--images" in sys.argv:
    import render
    render.COLOR.update({k: r.colour for k, r in rows.items()})
    from shape import mesh  # noqa: F401
    out = HERE / "images"
    render.shot("noses.jpg", [("TrackerShell", lid), ("TrackerBase", base), ("panel A", T["panel A"]), ("BootTracker", pods.SHELLS["tracker"]["BootTracker"]), ("cable A", T["cable A"]),
                              ("GNSS patch", away(one, 36)), ("second GNSS patch", away(two, 36))], (-1, -.55, .45), size=(1500, 1000), zoom=1.3, out=out)
    up = ("carrier", "carrier parts", "MAX-M10S", "receiver INA228", "receiver INA228 plug", "receiver module wires", "receiver feed", "Connect Kit", "SMA adapter")
    cut = box(-90, 0, -10, 150, 300, 80)
    render.shot("receiver-cut.jpg", [(k, T[k] ^ box(-65, 0, 0, 100, 200, 60)) for k in up] + [("TrackerBase", base ^ box(-65, 0, -5, 100, 200, 60)), ("TrackerShell", lid ^ box(-65, 0, -5, 100, 200, 60))], (1, 0, 0), size=(1700, 750), zoom=1.9, flat=True, out=out,
                labels=[("MAX-M10S", -16, 0, 20.4), ("INA228 0x45, face down", -16, -6, 16.4), ("its Qwiic plug", -16, 9, 14), ("carrier", -16, 10, 6.4), ("SMA adapter", -15, 34, 20)])
    show = [k for k in T if rows[k].ride != "shell" and k not in ("near panel plug", "MAX-M10S", "IMU", "IMU Qwiic plug", "spare lead", "GNSS lead", "second GNSS lead", "GNSS lead joint", "SMA adapter")]
    render.shot("under-receiver.jpg", [("TrackerBase", base)] + [(k, T[k]) for k in show], (0, 0, 1), up=(-1, 0, 0), size=(1700, 1000), zoom=1.2, flat=True, out=out,
                labels=[("INA228 0x45, under the receiver", -16, -6, 17.2), ("wires to the MAX-M10S's J3 holes", -27, -10, 18), ("Qwiic cable, switched 3.3 V", 14, 4.9, 16), ("its plug in CUE_R", 29.7, -11, 12), ("LTE lead", 30, -42.5, 20), ])

print("PASS all of Osprey's own checks" if not failures else "FAILED: " + "; ".join(failures))
sys.exit(bool(failures))
