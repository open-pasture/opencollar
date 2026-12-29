"""Check Pannier 11A and compare it with Dimple 09D (hardware/alpha).

    python -B verify.py        exits 1 if any limit is broken

Geometry checks are nominal: no shrinkage, warp or wear. Masses marked est are
not measured. Balance is a model without friction. Nothing here is evidence of
fit, sealing or behaviour on an animal.
"""
from itertools import combinations
import csv
import math
from pathlib import Path
import subprocess
import sys

import balance as bal
import pannier as c
from pannier import M, np, tm

KIT = Path(__file__).resolve().parent.parent
ALPHA = KIT.parent / "alpha" / "stl"
failures = []


def ok(name, good, detail=""):
    print(("PASS " if good else "FAIL ") + name + (f"  {detail}" if detail != "" else ""))
    if not good:
        failures.append(name)


def overlap(a, b):
    return (a ^ b).volume()


def clashes(solids):
    return [(n, k, round(v, 3)) for (n, a), (k, b) in combinations(solids.items(), 2) if (v := overlap(a, b)) > 1e-3]


def lift(s, h, n=24):
    """Volume a part sweeps when it is pulled straight out along +Z."""
    return c.add(s.translate((0, 0, h * i / n)) for i in range(n + 1))


# ------------------------------------------------------------------- fit
P = {k: v[0] for k, v in c.PARTS.items()}
strap = c.box(0, 0, -c.STRAP_T, 70, c.STRAP_W, c.STRAP_T)      # flat only under the clamp; it curves away after
shell = {"body": P["PodBody"], "lid": P["PodLid"], "saddle": P["PodSaddle"], "strap": strap,
         "lid screws": c.lid_screws(), "clamp screws": c.clamp_screws()}
pods = {"tracker": {"shelf": P["PatchShelf"], **c.left_contents()}, "battery": c.right_contents()}
for name, contents in pods.items():
    s = {**shell, **contents}
    ok(f"{name} pod: nothing overlaps", not (h := clashes(s)), h or f"{len(s) * (len(s) - 1) // 2} pairs")
    # The buzzer board comes off its pins, slides clear of the rim, then lifts out.
    out = lift(contents["buzzer"], 4) + lift(contents["buzzer"].translate((-1, 6, 4)), 30)
    ok(f"{name} pod: buzzer comes out", overlap(out, P["PodBody"]) < 1e-3)
    stuck = [(k, round(v, 2)) for k, x in contents.items() if k not in ("panel", "vent", "cable", "spare", "lte", "buzzer")
             if (v := overlap(lift(x, 30), P["PodBody"])) > 1e-3]
    ok(f"{name} pod: every part lifts straight out", not stuck, stuck or "")
    held = [(k, round(v, 2)) for k, x in contents.items() if k != "panel" if (v := overlap(lift(P["PodLid"], 20), x)) > 1e-3]
    ok(f"{name} pod: lid lifts straight off", not held, held or "")
ok("battery stays clear of the lid", c.RIM - pods["battery"]["pack"].bounding_box()[5] >= 1, f"{c.RIM - pods['battery']['pack'].bounding_box()[5]:.1f} mm")
near = P["PodLid"].min_gap(pods["tracker"]["patch"], 10)
ok("patch stays clear of the lid", near >= 0.7, f"{near:.2f} mm")
throat = {"shoe": P["ThroatShoe"], "saddle": P["ThroatSaddle"], "strap": strap, "screws": c.clamp_screws(), **c.throat_contents()}
ok("throat: nothing overlaps", not (h := clashes(throat)), h or "")
ok("throat: steel is trapped by the saddle and strap", overlap(lift(c.throat_contents()["steel"], -10), P["ThroatSaddle"] + strap) > 1000)
for t in (3.0, 4.0):
    hits = [overlap(c.clamp_screws(t), P[k]) for k in ("PodBody", "ThroatShoe")]
    ok(f"M3 x 12 clears every blind hole with a {t:.0f} mm strap", max(hits) < 1e-3, f"{12 - c.SEAT - t:.0f} mm into the insert hole")

# ------------------------------------------------------------------ seal
g = c.groove
cord = sum(np.linalg.norm(np.diff(np.vstack([p, p[:1]]), axis=0), axis=1).sum() for p in c.cord.to_polygons())
ok("seal is one closed ring", len(g.decompose()) == 1 and g.num_contour() == 2, f"cord length {cord:.0f} mm")
bores = c.add(c.dot(x, y, c.INSERT_D / 2) for x, y in c.LID_SCREWS)


def land(a, b, limit):
    """True when b, grown by limit, still misses a."""
    return (c.grow(b, limit) ^ a).area() < 1e-3


ok("every screw is outside the seal", (c.seal ^ bores).area() < 1e-6 and land(g, bores, 1.5), "at least 1.5 mm of plastic between")
ok("outer and inner seal lands", (g ^ (c.outline - c.grow(c.outline, -1.55))).area() < 1e-6 and land(g, c.opening, 1.4), "1.6 and 1.5 mm")
heads = c.add(c.dot(x, y, c.HEAD_D / 2) for x, y in c.LID_SCREWS)
recess = c.rr(c.PANEL[0] + 1.4, c.PANEL[1] + 1.4, 1).translate((c.PANEL_X, 0))
ok("lid screw heads keep a wall to the edge chamfer and the panel",
   (c.grow(heads, 0.7) - c.grow(c.outline, -c.LID_EDGE)).area() < 1e-3 and land(recess, heads, 0.7), "at least 0.7 mm")
span = max(math.dist(c.LID_SCREWS[a], c.LID_SCREWS[b]) for a, b in ((0, 4), (4, 2), (1, 5), (5, 3), (0, 1), (2, 3)))
print(f"     longest run between lid screws {span:.0f} mm (09D: 130 mm)")

# ---------------------------------------------------- on three neck sizes
necks = {k: bal.Neck(v) for k, v in bal.NECKS.items()}
ride = c.RIDE
for name, n in necks.items():
    _, _, tilt, r = n.at(c.POD_AT)
    ends = [n.gap(c.POD_AT, e) + ride + c.STRAP_T for e in (-c.HX, c.HX)]
    room = n.gap(c.POD_AT, c.BORE_X - 8) + ride        # floor to the strap, which lies on the hide there
    off = tilt - c.PATCH_TILT
    _, z, _, _ = n.at(c.POD_AT, ride + c.STRAP_T)
    top = max(z + c.HX * math.sin(math.radians(tilt)) + h * math.cos(math.radians(tilt)) for h in (0, c.RIM + c.LID)) - n.b
    ok(f"{name} neck: pods stand no more than 15 mm above the nape", top <= 15, f"{top:+.0f} mm")
    print(f"     {name:6s} neck: pods lean {tilt:.0f} deg, ends stand {ends[0]:.0f} and {ends[1]:.0f} mm off the hide, patch {off:.0f} deg from straight up")
    ok(f"{name} neck: saddle never digs in", r <= c.ARCH_POD, f"hide radius {r:.0f}, arch {c.ARCH_POD}")
    under = float(n.at(n.girth / 2)[3])
    ok(f"{name} neck: throat saddle never digs in", under <= c.ARCH_THROAT + 0.5, f"hide radius {under:.0f}, arch {c.ARCH_THROAT}")
    ok(f"{name} neck: cable leaves under the pod with room to turn", room >= c.CABLE + 2, f"{room:.0f} mm for a {c.CABLE} mm cable")
    ok(f"{name} neck: GNSS patch within 35 deg of straight up", abs(off) <= 35)

# What the patch sees over the ridge and the other pod.
n = necks["middle"]
x0, z0, tilt, _ = n.at(c.POD_AT, ride + c.STRAP_T)
th = math.radians(tilt)


def world(x, z):
    return x0 + x * math.cos(th) + z * math.sin(th), z0 - x * math.sin(th) + z * math.cos(th)


px, pz = world(*c.PATCH_AT)
other = [(-a, b) for a, b in (world(x, z) for x, z in ((-c.HX, 0), (-c.HX, c.RIM + c.LID), (c.HX, c.RIM + c.LID)))]
ridge = [n.at(s, 14)[:2] for s in np.arange(-60, 40, 5)]
mask = max(math.degrees(math.atan2(z - pz, px - x)) for x, z in other + ridge if x < px)
ok("ridge and far pod hide less than 40 deg of sky on one side", mask < 40, f"{mask:.0f} deg")
edge = (c.PANEL_X - c.PANEL[0] / 2 - c.PATCH_AT[0], c.RIM + c.LID - c.PATCH_AT[1])
tl = math.radians(c.PATCH_TILT)
angle = math.degrees(math.acos((-edge[0] * math.sin(tl) + edge[1] * math.cos(tl)) / math.hypot(*edge)))
ok("solar panel is outside the patch's main view", angle >= 75, f"{angle:.0f} deg off its axis")
gap = c.left_contents()["lte"].bounding_box()[0] - c.left_contents()["patch"].bounding_box()[3]
ok("LTE and GNSS antennas are apart", gap > 60, f"{gap:.0f} mm")

# ----------------------------------------------------------------- cable
sock = c.on_carrier(65, 46)                      # harness socket on the carrier
left_in = abs(c.BORE_X - sock[0]) + abs(sock[1]) + 15
over = 2 * (c.POD_AT + c.BORE_X) + 20             # bore to bore over the ridge with slack
right_in = abs(c.BORE_X + c.PACK[0] / 2) + 60
print(f"     cable: {left_in:.0f} + {over:.0f} + {right_in:.0f} = {left_in + over + right_in:.0f} mm, cut 400")
ok("400 mm of cable reaches", left_in + over + right_in <= 370)
ok("bridge covers the open run between the pods", c.SLEEVE_L >= c.RIDGE_GAP + 7, f"{2 * c.SLEEVE_L:.0f} over {2 * c.RIDGE_GAP:.0f} mm")
hump = P["Bridge"].bounding_box()[4]
low = min(n.gap(c.POD_AT, c.SLEEVE_L - c.POD_AT) + ride for n in necks.values())
ok("bridge tucks under both pods", hump <= low - 1, f"{hump:.1f} mm high in {low:.0f} mm")
ok("bridge stops short of both clamps", c.SLEEVE_L <= c.POD_AT - 38)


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
ok("repository watertight gate passes on every STL", gate.returncode == 0, (gate.stdout.strip().splitlines() or [gate.stderr[-200:]])[-1])
new_over = 0
for name, (s, count, _) in c.PARTS.items():
    a = tm.load(KIT / "stl" / (name + ".stl"))
    assert abs(a.volume - s.volume()) / s.volume() < 1e-3, f"{name}: rerun pannier.py"
    area, (peak, z) = unsupported(a)
    new_over += area * count
    print(f"     {name:12s} x{count}  wide overhang {area:5.1f} cm2 (largest at z {z:.1f})")
OLD = (("Body", 3), ("A", 1), ("B", 1), ("C", 1), ("Plate", 3), ("Cassette", 1))
old_over = sum(unsupported(tm.load(ALPHA / (k + ".stl")))[0] * q for k, q in OLD)

# --------------------------------------------------------------- balance
sliced = {(r["design"], r["part"]): r for r in csv.DictReader(open(KIT / "print" / "slices.csv"))}
g11, g09 = ({k: float(r["part_only_g"]) for (d, k), r in sliced.items() if d == want} for want in ("11A", "09D"))
steel = c.throat_contents()["steel"].volume() * c.STEEL
pod = g11["PodBody"] + g11["PodLid"] + g11["PodSaddle"] + 31.6 + 2.85 + 6 + 18   # panel, buzzer, haptic and motor est, screws est
tracker = pod + g11["PatchShelf"] + 20 + 40 + 20        # Kit; carrier, M10S and IMU est; antennas and adapter est
battery = pod + 155 + 5                                 # Adafruit 353; fuse, NTC and wiring est
nape = 2 * g11["Bridge"] + 20                               # TPU sleeve and cable est
shoe = g11["ThroatShoe"] + g11["ThroatSaddle"] + 6
throat_g = shoe + steel
collar = tracker + battery + nape + throat_g + 130
print(f"     tracker pod {tracker:.0f} g, battery pod {battery:.0f} g, nape {nape:.0f} g, throat {throat_g:.0f} g, collar {collar:.0f} g with strap")
ok("collar is lighter than Dimple 09D", collar < 1365, f"{collar:.0f} g against 1365")

rows = []


def layout(tag, up, down):
    for name, n in necks.items():
        at, k, back, pull = bal.turn(n, up + down(n))
        rows.append([tag, name, round(bal.tipping(n, up), 1), "" if at is None else round(at), round(k), round(back), round(pull, 1)])
        print(f"     {tag:34s} {name:6s} top-heavy pull {rows[-1][2]:6.1f} N/m, settles {rows[-1][3]!s:>4} mm, comes back from {back:3.0f} deg")
    return [r for r in rows if r[0] == tag]


pair = [(-c.POD_AT, tracker, 24), (c.POD_AT, battery, 24), (0, nape, 6)]
top = tracker + battery + nape
one = layout("same mass, all on the ridge", [(0, top, 24)], lambda n: [(n.girth / 2, throat_g, 15)])
bare = layout("11A, no throat weight", pair, lambda n: [])
for bars in (0, 1, 2, 3):
    w = shoe + steel * bars / c.BARS
    layout(f"11A, {bars} bars ({w:.0f} g)", pair, lambda n, w=w: [(n.girth / 2, w, 15)])


def trim(n, w):
    """Slide the throat weight toward the lighter pod until the pods sit level."""
    d = np.linspace(0, 20, 41)
    at = [bal.turn(n, pair + [(n.girth / 2 + x, w, 15)])[0] for x in d]
    return d[int(np.argmin([99 if a is None else abs(a) for a in at]))]


final = layout("11A as drawn, weight trimmed", pair, lambda n: [(n.girth / 2 + trim(n, throat_g), throat_g, 15)])
light = [(-c.POD_AT, tracker, 24), (c.POD_AT, battery - 60, 24), (0, nape, 6)]
layout(f"option: Adafruit 354 battery ({collar - 60:.0f} g)", light, lambda n: [(n.girth / 2, throat_g, 15)])
slides = [abs(trim(n, throat_g)) for n in necks.values()]
ratio = [b[2] / a[2] for a, b in zip(one, bare)]
ok("straddling cuts the top-heavy pull to a third or less", max(ratio) <= 1 / 3, ", ".join(f"{r:.0%}" for r in ratio))
ok("collar settles level", all(abs(r[3]) <= 2 for r in final))
ok("collar comes back after a 35 degree knock on every neck", all(r[5] >= 35 for r in final), ", ".join(f"{r[5]}" for r in final))
ok("a small slide of the throat weight levels unequal pods", 0 < max(slides) <= 15, f"{min(slides):.0f} to {max(slides):.0f} mm")
sun = [bal.winter_sun([n.at(c.POD_AT)[2], -n.at(c.POD_AT)[2]]) for n in necks.values()]
ok("two leaning panels beat one level panel", min(sun) > 1.5, ", ".join(f"{s:.2f}x" for s in sun))

with open(KIT / "cad" / "balance.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["layout", "neck", "top_heavy_pull_N_per_m", "settles_mm", "stiffness_N_per_m", "comes_back_from_deg", "strongest_pull_N"])
    w.writerows(rows)
with open(KIT / "cad" / "compare.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["measure", "unit", "Dimple 09D", "Pannier 11A"])
    w.writerow(["printed pieces", "count", sum(q for _, q in OLD), sum(v[1] for v in c.PARTS.values())])
    for label, unit, key, scale in (("filament", "g", "grams_each", 1), ("print time, same P2S PETG profile", "h", "minutes_each", 60)):
        w.writerow([label, unit] + [round(sum(float(r[key]) * int(r["count"]) for (d, _), r in sliced.items() if d == want) / scale, 1 if scale > 1 else None)
                                    for want in ("09D", "11A")])
    w.writerow(["wide overhang needing support", "cm2", round(old_over), round(new_over)])
    w.writerow(["screws through the sealed volume", "count", 12, 0])
    w.writerow(["longest run between lid screws", "mm", 130, round(span)])
    w.writerow(["throat weight, est", "g", 604, round(throat_g)])
    w.writerow(["collar mass, est", "g", 1365, round(collar)])

print("PASS all nominal checks" if not failures else "FAILED: " + ", ".join(failures))
sys.exit(bool(failures))
