"""Check Crest 10A and score it against Dimple 09D (hardware/alpha).

    python -B verify.py        exits 1 if any limit is broken

Geometry checks are nominal: no shrinkage, warp or wear. Masses marked est are
not measured. Nothing here is evidence of fit, sealing or behaviour on an animal.
"""
from itertools import combinations
import csv
import math
import subprocess
import sys
from pathlib import Path

import crest as c
from crest import M, np, tm

KIT = Path(__file__).resolve().parent.parent
ALPHA = KIT.parent / "alpha" / "stl"
failures = []


def ok(name, good, detail=""):
    print(("PASS " if good else "FAIL ") + name + (f"  {detail}" if detail != "" else ""))
    if not good:
        failures.append(name)


def overlap(a, b):
    return (a ^ b).volume()


def clashes(solids, allowed=()):
    out = []
    for (n, a), (k, b) in combinations(solids.items(), 2):
        v = overlap(a, b)
        if v > 1e-3 and {n, k} not in [set(x) for x in allowed]:
            out.append((n, k, round(v, 3)))
    return out


def lift(s, h, n=24):
    """Volume a part sweeps when it is pulled straight out along +Z."""
    return c.add(s.translate((0, 0, h * i / n)) for i in range(n + 1))


# ------------------------------------------------------------------- fit
P = {k: v[0] for k, v in c.PARTS.items()}
strap = c.box(0, 0, -c.STRAP_T, 240, c.STRAP_W, c.STRAP_T)
crest = {"body": P["CrestBody"], "lid": P["CrestLid"], "saddle": P["Saddle"], "strap": strap,
         "lid screws": c.lid_screws(), "clamp screws": c.clamp_screws(), **c.crest_contents()}
# Screws cut their thread in inserts, not in plastic: shank 3.0 in a 4.0 pilot clears.
ok("crest: nothing overlaps", not (h := clashes(crest)), h or f"{len(crest) * (len(crest) - 1) // 2} pairs")
throat = {"shoe": P["ThroatShoe"], "saddle": P["Saddle"], "strap": strap, "screws": c.clamp_screws(), **c.throat_contents()}
ok("throat: nothing overlaps", not (h := clashes(throat)), h or "")
ear = {"body": P["EarBody"], "lid": P["EarLid"], "keeper": P["EarKeeper"], "strap": strap, "screws": c.ear_screws(), **c.ear_contents()}
ok("ear: nothing overlaps", not (h := clashes(ear)), h or "")

for t in (3.0, 4.0):
    up = c.STRAP_T - t
    hits = [overlap(c.clamp_screws(t), P[k]) for k in ("CrestBody", "ThroatShoe")] + [overlap(c.ear_screws(t), P["EarBody"])]
    ok(f"M3 x 12 clears every blind hole with a {t:.0f} mm strap", max(hits) < 1e-3, f"{12 - c.SEAT - t:.0f} mm into the insert hole")

contents = c.crest_contents()
for k in ("carrier", "kit", "m10s", "sma", "imu", "harness_plug", "cue_plugs", "pack", "patch"):
    v = overlap(lift(contents[k], 30), P["CrestBody"])
    if v > 1e-3:
        ok(f"{k} lifts straight out", False, round(v, 2))
ok("crest: every board, the pack and the patch lift straight out", not any("lifts" in f for f in failures))
ok("crest: lid lifts straight off", max(overlap(lift(P["CrestLid"], 20), v) for k, v in {"body": P["CrestBody"], **contents}.items() if k != "panel") < 1e-3)
ok("throat: steel is trapped by the saddle and strap", overlap(lift(c.throat_contents()["steel"], -10), P["Saddle"] + strap) > 1000)
stack = max(v.bounding_box()[5] for k, v in contents.items() if k != "panel")
ok("crest: contents stay under the lid", c.RIM - stack >= 0.9, f"{c.RIM - stack:.2f} mm")

# ------------------------------------------------------------------ seal
g = c.groove
ok("seal is one closed ring", len(g.decompose()) == 1 and g.num_contour() == 2, f"cord length {tm_len:.0f} mm" if (tm_len := sum(
    np.linalg.norm(np.diff(np.vstack([p, p[:1]]), axis=0), axis=1).sum() for p in c.cord.to_polygons())) else "")
bores = c.add(c.dot(x, y, c.INSERT_D / 2) for x, y in c.LID_SCREWS)


def land(a, b, limit):
    """True when b, grown by limit, still misses a."""
    return (c.grow(b, limit) ^ a).area() < 1e-3


ok("every screw is outside the seal", (c.seal ^ bores).area() < 1e-6 and land(g, bores, 1.5), "at least 1.5 mm of plastic between")
ok("outer and inner seal lands", (g ^ (c.outline - c.grow(c.outline, -1.55))).area() < 1e-6 and land(g, c.opening, 1.4), "1.6 and 1.5 mm")
heads = c.add(c.dot(x, y, c.HEAD_D / 2) for x, y in c.LID_SCREWS)
recess = c.rr(c.PANEL[0] + 1.4, c.PANEL[1] + 1.4, 1).translate((0, c.PANEL_Y))
ok("lid screw heads keep a wall to the edge chamfer and the panel", (c.grow(heads, 0.8) - c.grow(c.outline, -c.LID_EDGE)).area() < 1e-3 and land(recess, heads, 0.8), "at least 0.8 mm")
spans = []
for a, b in ((0, 4), (4, 1), (2, 5), (5, 3), (0, 2), (1, 3)):
    spans.append(math.dist(c.LID_SCREWS[a], c.LID_SCREWS[b]))
print(f"     longest run between lid screws {max(spans):.0f} mm (09D: 130 mm)")

# --------------------------------------------------------------- antennas
panel = contents["panel"].project()
patch, lte = contents["patch"].project(), contents["lte"].project()
steel_free = contents["pack"].project()
ok("panel shades neither antenna", (panel ^ patch).area() < 1e-6 and (panel ^ lte).area() < 1e-6, f"patch gap {patch.bounds()[1] - panel.bounds()[3]:.1f} mm")
ok("patch is not over the pack", (steel_free ^ patch).area() < 1e-6)
ok("LTE and GNSS antennas at opposite ends", patch.bounds()[1] - lte.bounds()[3] > 120, f"{patch.bounds()[1] - lte.bounds()[3]:.0f} mm apart")


# -------------------------------------------------------------- printing
def unsupported(a, layer=0.2, reach=0.25, bridge=5.0):
    """Area in cm2 a printer must hold up: each layer beyond the one below plus
    reach (just over 45 degrees), ignoring strips a nozzle bridges under `bridge`."""
    s = M(c.m.Mesh(a.vertices.astype("f"), a.faces.astype("uint32")))
    z1, total, worst = a.bounds[1, 2], 0.0, (0, 0)
    below = s.slice(layer / 2)
    for z in np.arange(1.5 * layer, z1, layer):
        now = s.slice(float(z))
        over = now - c.grow(below, reach)
        over = c.grow(c.grow(over, -bridge / 2), bridge / 2)
        if over.area() > worst[0]:
            worst = (over.area(), z)
        total += over.area()
        below = now
    return total / 100, worst


gate = subprocess.run([sys.executable, "-I", str(KIT.parents[1] / "scripts/check-stl-watertight.py"),
                       *map(str, sorted((KIT / "stl").rglob("*.stl")))], capture_output=True, text=True, cwd=KIT)
ok("repository watertight gate passes on every STL", gate.returncode == 0, gate.stdout.strip().splitlines()[-1])

rows = []
for name, (s, n, _) in c.PARTS.items():
    a = tm.load(KIT / "stl" / (name + ".stl"))
    assert abs(a.volume - s.volume()) / s.volume() < 1e-3, f"{name}: rerun crest.py"
    area, (peak, z) = unsupported(a)
    contact = M(c.m.Mesh(a.vertices.astype("f"), a.faces.astype("uint32"))).slice(0.05).area() / 100
    rows.append((name, n, a.volume * .00127 * n, area * n))
    print(f"     {name:11s} x{n}  bed contact {contact:5.1f} cm2  wide overhang {area:5.1f} cm2 (largest at z {z:.1f})")
old = []
for name, n in (("Body", 3), ("A", 1), ("B", 1), ("C", 1), ("Plate", 3), ("Cassette", 1)):
    a = tm.load(ALPHA / (name + ".stl"))
    old.append((name, n, a.volume * .00127 * n, unsupported(a)[0] * n))
new_over, old_over = sum(r[3] for r in rows), sum(r[3] for r in old)
print(f"     wide overhang per collar: 10A {new_over:.0f} cm2, 09D {old_over:.0f} cm2")

# --------------------------------------------------------------- balance
# Sliced masses without support waste (print/slices.csv). Project rule, from
# docs/COLLAR-FIRST-PRINCIPLES.md: mass under the neck at least 1.8 times the mass above.
sliced = {(r["design"], r["part"]): r for r in csv.DictReader(open(KIT / "print" / "slices.csv"))}
g10 = {k: float(r["part_only_g"]) for (d, k), r in sliced.items() if d == "10A"}
g09 = {k: float(r["part_only_g"]) for (d, k), r in sliced.items() if d == "09D"}
steel = c.throat_contents()["steel"].volume() * c.STEEL
print(f"     throat steel {steel:.0f} g")
crest_mass = {"printed": g10["CrestBody"] + g10["CrestLid"] + g10["Saddle"], "P124 panel": 31.6, "pack 354": 95,
              "Connect Kit": 20, "carrier, M10S, IMU (est)": 40, "patch and LTE (est)": 20, "screws, inserts, cord (est)": 18}
ear_mass = {"printed": g10["EarBody"] + g10["EarLid"] + g10["EarKeeper"], "buzzer": 2.85, "haptic, motor, cable, screws (est)": 11}
throat_mass = {"printed": g10["ThroatShoe"] + g10["Saddle"], "steel": steel, "screws": 6}
new = [("crest", "up", crest_mass), ("ears", "up", {k: 2 * v for k, v in ear_mass.items()}), ("throat", "down", throat_mass)]
shell = g09["Body"] + g09["Plate"]
podA = {"printed": shell + g09["A"], "panel": 31.6, "cell": 46, "Kit": 20, "charger, IMU, cue boards, antennas (est)": 60, "screws, inserts, cord (est)": 18}
podB = {"printed": shell + g09["B"], "panel": 31.6, "cell": 46, "charger, XIAO, cue boards (est)": 40, "screws, inserts, cord (est)": 18}
podC = {"printed": shell + g09["C"] + g09["Cassette"], "steel, all 8 layers": 8 * 50.29, "screws, inserts, ties (est)": 20}
base = [("A", "up", podA), ("B", "up", podB), ("C", "down", podC)]


def balance(name, stations, strap_g=130):
    up, down = (sum(sum(x.values()) for _, side, x in stations if side == want) for want in ("up", "down"))
    print("     " + name + ": " + ", ".join(f"{k} {sum(x.values()):.0f} g" for k, _, x in stations))
    print(f"     {name}: above {up:.0f} g, below {down:.0f} g, ratio {down / up:.2f}, collar {up + down + strap_g:.0f} g with strap")
    return down / up, up + down + strap_g


# The strap crosses at y = 0. A pod that is heavy at one end tips along the spine.
at = {"P124 panel": c.PANEL_Y, "pack 354": c.PACK_Y, "Connect Kit": c.on_carrier(12.4, 0)[1],
      "carrier, M10S, IMU (est)": c.on_carrier(40, 0)[1], "patch and LTE (est)": c.PATCH_Y, "screws, inserts, cord (est)": 0}
a = {k: c.mesh(P[k]).center_mass[1] for k in ("CrestBody", "CrestLid", "Saddle")}
cg = (sum(g10[k] * a[k] for k in a) + sum(crest_mass[k] * y for k, y in at.items())) / sum(crest_mass.values())
ok("crest centre of mass is over the strap", abs(cg) <= 5, f"{cg:+.1f} mm along the spine")

# Cue cables: carrier socket to gland, along the strap, then to the buzzer.
sx0, sy0 = c.on_carrier(33.8, 58.5)
for side, bench in ((1, 200), (-1, 300)):
    inside = abs(c.GLAND[0] - sy0) + abs(side * c.HX - sx0)
    need = inside + (c.EAR_AT - c.HX - 21) + c.GLAND[1] + 15 + 20
    ok(f"{bench} mm Qwiic cable reaches the {'+X' if side > 0 else '-X'} ear pod", need <= bench, f"{need:.0f} mm with 20 slack")

b9 = balance("09D", base)
b10 = balance("10A", new)
ok("bottom to top ratio at least 1.8", b10[0] >= 1.8, f"{b10[0]:.2f}")

out = KIT / "cad" / "compare.csv"
with open(out, "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["measure", "unit", "Dimple 09D", "Crest 10A"])
    w.writerow(["printed pieces", "count", sum(r[1] for r in old), sum(r[1] for r in rows)])
    for label, unit, key, scale in (("filament", "g", "grams_each", 1), ("print time, same P2S PETG profile", "h", "minutes_each", 60)):
        t = [sum(float(r[key]) * int(r["count"]) for (d, _), r in sliced.items() if d == want) / scale for want in ("09D", "10A")]
        w.writerow([label, unit] + [round(v, 1) if scale > 1 else round(v) for v in t])
    w.writerow(["wide overhang needing support", "cm2", round(old_over), round(new_over)])
    w.writerow(["screws through the sealed volume", "count", 12, 0])
    w.writerow(["longest run between lid screws", "mm", 130, round(max(spans))])
    w.writerow(["bottom to top mass ratio", "", round(b9[0], 2), round(b10[0], 2)])
    w.writerow(["collar mass, est", "g", round(b9[1]), round(b10[1])])
print("FAILED: " + ", ".join(failures) if failures else "PASS all nominal checks")
raise SystemExit(bool(failures))
