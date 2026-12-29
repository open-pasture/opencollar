"""Which way the ISM330DHCX's X, Y and Z point on this collar, and what gravity can say about collar slide.

    cd platform && ~/pannier-venv/bin/python -B ../kestrel/axes.py            tables and checks, exits 1 if one fails
    ... axes.py --draw                                                                      also writes images/axes-pod.jpg and axes-neck.jpg

Three frames, all right-handed. Rows of each matrix are the new axes written in the old frame.
    CHIP  X, Y, Z as the chip reports them. A gyro reads + for a right-hand turn about the same axis (DS13012 rev 7, Figure 4).
    POD   X toward the throat, Y along the spine toward the cable end of the pod, Z away from the neck (platform/cad/spec.py).
    NECK  X along the neck toward the head, Y round the neck, down from the ridge on the tracker's side, Z out from the hide at the pod.
    WORLD X across toward the tracker, Y along the spine, Z up, head level (platform/cad/assembly.py).

Where the chip's direction comes from: DS13012 Figure 4 puts pin 1 at the corner -X, +Y seen from above. Adafruit's board file has the chip unturned
with pad 1 at -1.16, +0.75, and arrows on the silkscreen: X along the board's length, Y away from the 9-pin row, Z up. The product photos of 4502 show the
same arrows. The carrier turns the board half a turn (carrier SPEC.md section 8), so its pin row is toward the ridge.
"""
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "platform" / "cad"))
import assembly
import balance as bal
import parts
import pods
from shape import M, box
from spec import POD_AT, RIDE, STRAP_T

# Rows: chip X, Y, Z in the pod frame.
CHIP_IN_POD = np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1]])
# PROPOSED: the platform does not say which end faces the head. With the cable end toward the tail the tracker is on the cow's left, and the chip's axes ARE
# the neck's axes. Fitted the other way round, the tracker is on the right, X points to the tail, and Y and Z stay as they are.
POD_IN_NECK = np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1]])         # rows: along, round, out in the pod frame


def neck(sample, slide_deg=0.0):
    """Chip reading (n, 3) to along, round, out. slide_deg is the collar's own turn about the neck: positive takes the pod further from the ridge."""
    a = np.atleast_2d(sample) @ CHIP_IN_POD @ POD_IN_NECK.T
    s, c = np.sin(np.radians(slide_deg)), np.cos(np.radians(slide_deg))
    return a @ np.array([[1, 0, 0], [0, c, -s], [0, s, c]]).T


def lean(girth, slide=0.0):
    """How far the pod leans from level, degrees, with the collar moved `slide` mm round the neck."""
    return float(bal.Neck(girth).at(POD_AT + slide)[2])


def at_rest(tilt, pitch=0.0, skew=0.0):
    """What the accelerometer reads, in g, standing still. pitch: neck down. skew: the pod turned flat on the hide."""
    t, p, k = np.radians([tilt, pitch, skew])
    pod = np.array([-np.sin(t) * np.cos(p), np.sin(p), np.cos(t) * np.cos(p)])
    pod = np.array([[np.cos(k), np.sin(k), 0], [-np.sin(k), np.cos(k), 0], [0, 0, 1]]) @ pod
    return CHIP_IN_POD @ pod


def lean_from(g):
    """The lean from a still reading. Neck pitch drops out of it."""
    return float(np.degrees(np.arctan2(-g[1], g[2])))


def pitch_from(g):
    return float(np.degrees(np.arcsin(np.clip(-g[0] / np.linalg.norm(g), -1, 1))))


def placed(n, p):
    """Pod axes in the world, read off the drawing: a small ball moved 10 mm along each axis."""
    side, turn = assembly.POD_TURN[p]
    mid = lambda v: (lambda b: np.array([(b[i] + b[i + 3]) / 2 for i in range(3)]))(assembly.place(n, M.sphere(1, 24).translate(tuple(map(float, v))), side * POD_AT, RIDE + STRAP_T, turn).bounding_box())
    return np.array([(mid(10 * e) - mid(0 * e)) / 10 for e in np.eye(3)])


failures = []


def ok(name, good, detail=""):
    print(("PASS " if good else "FAIL ") + name + (f"  {detail}" if detail else ""))
    if not good:
        failures.append(name)


def main():
    ok("the neck's axes are the chip's own, if the cable end faces the tail", np.array_equal(neck(np.eye(3)), np.eye(3)), "chip X = along to the head, Y = round to the throat, Z = out")
    ok("the chip's axes are right-handed in the pod", round(np.linalg.det(CHIP_IN_POD)) == 1, "chip X = pod -Y, chip Y = pod +X, chip Z = pod +Z")
    # The carrier drawing, with no use of the matrix above: board corners as the platform places them.
    pin1, pin9, hole = (np.array(pods.on_carrier(26.5 + 25.4 - x, 33.5 + y)) for x, y in ((2.54, 2.54), (22.86, 2.54), (2.54, 15.24)))
    x, y = (pin9 - pin1) / 20.32, (hole - pin1) / 12.7
    ok("the carrier drawing agrees", np.allclose([x, y], CHIP_IN_POD[:2, :2]), f"along the pin row, pin 1 to 9, is pod {np.round(x) + 0}; pin row to holes is pod {np.round(y) + 0}")
    imus = [r for r in parts.ROWS if r.item == "Adafruit 4502 ISM330DHCX"]
    ok("one IMU row serves all five collars, and it is in the tracker pod", len(imus) == 1 and set(imus[0].collars) == set("FWKOS") and imus[0].pod == "tracker")
    print("\nneck    lean  chip axis: in the world (across to the tracker, along the spine to the cable end, up)            still, head level")
    for name, girth in bal.NECKS.items():
        n = bal.Neck(girth)
        tracker, battery = placed(n, "tracker"), placed(n, "battery")
        t = lean(girth)
        want = np.array([[np.cos(np.radians(t)), 0, -np.sin(np.radians(t))], [0, 1, 0], [np.sin(np.radians(t)), 0, np.cos(np.radians(t))]])
        chip = CHIP_IN_POD @ tracker
        g = at_rest(t)
        print(f"{name:7s} {t:4.1f}  " + "  ".join(f"{a} {np.round(v, 2) + 0}" for a, v in zip("XYZ", chip)) + f"   {np.round(g, 2) + 0} g")
        ok(f"{name}: the drawing leans the pod as computed", np.allclose(tracker, want, atol=2e-3))
        ok(f"{name}: gravity in the drawing matches the still reading", np.allclose(chip[:, 2], g, atol=2e-3))
        ok(f"{name}: the battery pod is the same half a turn round, so an IMU there would read X and Y reversed. There is none", np.allclose(battery, [-tracker[0] * [1, 1, -1], -tracker[1], tracker[2] * [-1, 1, 1]], atol=2e-3))
    worst = max(abs(lean_from(at_rest(t, p)) - t) for t in (40, 50, 60) for p in (-60, -20, 0, 30, 70))
    ok("the lean comes back from a still reading at any neck pitch", worst < 1e-9)
    along = neck(at_rest(lean(1070), pitch=30))[0]
    ok("head down reads minus on the along axis", along[0] < 0, f"30 deg down: along, round, out = {np.round(along, 2)} g")

    print("\nCollar turning round the neck, from gravity alone")
    for name, girth in bal.NECKS.items():
        t = lean(girth)
        per = (lean(girth, 5) - lean(girth, -5)) / 10
        print(f"{name:7s} {per:.2f} deg per mm; slid 20 mm down {lean(girth, 20) - t:+.1f}, 20 mm up {lean(girth, -20) - t:+.1f} deg. "
              f"1 deg of error is {1 / per:.1f} mm. Uncalibrated chip offset, 10 mg typical and 65 mg at most: {np.degrees(.010):.1f} and {np.degrees(.065):.1f} deg")
    t = lean(1070)
    print("Pod turned flat on the hide (skew), middle neck, head level: read as")
    for k in (5, 10, 20):
        g = at_rest(t, 0, k)
        print(f"     {k:2d} deg of skew looks like {pitch_from(g):+.1f} deg of neck pitch and {lean_from(g) - t:+.1f} deg of slide")
    print("\nPASS all axis checks" if not failures else "FAILED: " + "; ".join(failures))


def arrow(start, way, length, r=1.0):
    """A solid arrow from start."""
    way = np.asarray(way, float) / np.linalg.norm(way)
    s = M.cylinder(length - 4 * r, r, r, 32) + M.cylinder(4 * r, 2.2 * r, 0.01, 32).translate((0, 0, length - 4 * r))
    side = np.cross(way, [1, 0, 0] if abs(way[0]) < .9 else [0, 1, 0])
    side /= np.linalg.norm(side)
    return s.transform(np.c_[np.cross(side, way), side, way, start])


def draw():
    import render
    from render import COLOR, inside, shot
    COLOR.update({"X": "#c4302b", "Y": "#2e8b3d", "Z": "#2455a4", "dot": "#ffffff"})
    q = next(r for r in parts.ROWS if r.name == "IMU").solid().bounding_box()
    mid = np.array([(q[0] + q[3]) / 2, (q[1] + q[4]) / 2, q[5]])
    keep = [(k, s) for k, s in inside("tracker") if k in ("TrackerBase", "oring", "BootTracker", "carrier", "carrier parts", "Connect Kit", "IMU", "cable A")]
    tags, arrows = [], []
    for a, v, words in zip("XYZ", CHIP_IN_POD, ("X, toward the head", "Y, round the neck toward the throat", "Z, away from the neck")):
        arrows.append((a, arrow(mid, v, 42, 1.3)))
        tags.append((words, *(mid + 42 * v)))
    shot("axes-pod.jpg", keep + arrows, (-.55, .75, .8), size=(1600, 1000), zoom=1.2, out=HERE / "images", flat=True,
         labels=tags + [("Pin row, ridge side", mid[0] - 6.3, mid[1] - 8, mid[2]), ("Cable end, toward the tail (proposed)", -33, 27, 8)])
    n = bal.Neck(1070)
    top = box(0, 0, 0, 700, 700, 400)
    whole = [(k, s ^ top) for k, s in assembly.collar(1070, bought=False)] + [("neck", assembly.neck_solid(n, 260) ^ top)]
    b = assembly.place(n, M.sphere(.5, 24).translate((float(mid[0]), float(mid[1]), pods.HEIGHT["tracker"])), POD_AT, RIDE + STRAP_T).bounding_box()
    start = np.array([(b[i] + b[i + 3]) / 2 for i in range(3)])
    chip = CHIP_IN_POD @ placed(n, "tracker")
    arrows = [(a, arrow(start, v, 75, 2.2)) for a, v in zip("XYZ", chip)]
    shot("axes-neck.jpg", whole + arrows, (.8, -.75, .55), size=(1600, 1100), zoom=1.25, out=HERE / "images",
         labels=[(w, *(start + 75 * v)) for w, v in zip(("X: along the neck, toward the head", "Y: round the neck, toward the throat", "Z: out from the hide"), chip)])


if __name__ == "__main__":
    main()
    if "--draw" in sys.argv:
        draw()
    sys.exit(bool(failures))
