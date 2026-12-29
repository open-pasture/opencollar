"""Check a whole R1 collar: every part in its place, the lids, the seals, three necks, the files, mass and balance.

    python -B verify.py                              R1-01 Falcon, the common loadout, about 25 s
    python -B verify.py ../../osprey/collar.py       a collar that adds to it

Exits 1 if any limit is broken. Writes fit.csv and balance.csv in the collar's folder.
Geometry is nominal: no shrinkage, warp or wear. Masses marked est are not
measured. Balance is a model without friction. Nothing here is evidence of
fit, sealing or behaviour on an animal.
"""
import csv
from itertools import combinations
from pathlib import Path
import subprocess
import sys

import assembly
import balance as bal
import build
import loadout
import parts
import pods
from shape import M, bed, m, np, tm
from spec import CABLE_EDGE_A, POD_AT, POD_X, RIDE, STRAP_T, TAIL
import strapkit as kit
import study

HERE = Path(__file__).resolve().parent.parent
failures = []


def ok(name, good, detail=""):
    print(("PASS " if good else "FAIL ") + name + (f"  {detail}" if detail != "" else ""))
    if not good:
        failures.append(name)


print(f"=== R1 {loadout.NAME}: {len(pods.table('tracker'))} rows in the tracker pod, {len(pods.table('battery'))} in the battery pod")
ok("every number the collar changes exists", not loadout.unused(), loadout.unused() or "")
print("--- pods.py")
ok("every pod check", pods.check())
print("--- strapkit.py")
ok("every strap part check", not kit.main())

print("--- parts")
fit = []
for p in pods.PODS:
    rows = pods.table(p)
    solid = {r.name: r.solid() for r in rows}
    lid, base = (pods.PARTS[p.title() + k][0] for k in ("Shell", "Base"))
    for r in rows:
        if r.kind != "part":
            continue
        s = solid[r.name]
        gaps = sorted((round(s.min_gap(q, 30), 2), k) for k, q in [*solid.items(), ("lid", lid), ("base", base)] if k != r.name)
        touch, near = [k for v, k in gaps if v <= .03], next(q for q in gaps if q[0] > .03)
        fit.append([r.name, p, " x ".join(f"{v:g}" for v in r.size), r.label, r.source, *near, round(s.min_gap(lid, 30), 2), " and ".join(touch), r.power, r.item])
with open(loadout.FOLDER / "fit.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow("part pod size_mm size_label size_source min_clearance to gap_to_lid rests_on_or_joins power allocation_item".split())
    w.writerows(fit)
print(f"     {len(fit)} parts written to {loadout.FOLDER.name}/fit.csv")
everything = [r for p in pods.PODS for r in pods.table(p)]
ok("every size says how it is known", all(r.label in ("maker", "assumed", "measured") and r.source for r in everything))
ok("nothing claims to be measured", not [r.name for r in everything if r.label == "measured"], "INVENTORY.md has no caliper reading yet")
column = next(k for k in csv.DictReader(open(HERE.parent / "allocation.csv")).fieldnames if k.endswith(loadout.NAME))
want = {r["component"]: float(r[column]) for r in csv.DictReader(open(HERE.parent / "allocation.csv")) if float(r[column]) > 0}
here = {}
for r in everything:
    here.setdefault(r.item, []).append(r.name)
told = {**parts.SUBSTITUTED, **parts.OUTSIDE, **loadout.NOTES}
lost = [k for k in want if k not in here and k not in told]
ok(f"every line of {column} in allocation.csv has a place, a substitute or a reason", not lost, lost or f"{len(want)} lines: {sum(k in here for k in want)} in the pods, {sum(k in parts.SUBSTITUTED and k not in here for k in want)} substituted, {sum(k in parts.OUTSIDE and k not in here for k in want)} outside the pods")
few = [k for k in ("Adafruit 5832 INA228", "Voltaic P124, 6 V ETFE", "Adafruit 372, 10 kΩ NTC") if len([r for r in everything if r.item == k and r.kind == "part"]) != want[k]]
ok("current monitors, panels and thermistors are all there", not few, few or "")
line = lambda q: sum(float(np.linalg.norm(np.subtract(a, b))) for a, b in zip(q, q[1:]))
mouth, plug = (-30.0, 0.0, 22.9), parts.GPS_JACK
alone, first, second = line([mouth, plug]), line([mouth, parts.JOINT]), line([parts.JOINT, *parts.COAX, plug])
print(f"     GNSS lead: {alone:.0f} mm in a straight line from the nose to the Kit's GPS socket. The patch's own lead is about 44.")
ok("a 100 mm U.FL extension reaches, with 40 mm or more spare to lift the lid", first <= 34 and second <= 90 and 144 - first - second >= 40, f"{first:.0f} mm to the joint and {second:.0f} on to the socket, {144 - first - second:.0f} spare")
for what, used in (("I2C address", [(f"0x{r.i2c:02X}", r.name) for r in everything if r.i2c is not None]), ("GPIO", [(f"P0.{q:02d}", r.name) for r in everything for q in r.pins])):
    twice = [(a, b) for a, b in combinations(used, 2) if a[0] == b[0]]
    ok(f"no {what} is used twice", not twice, twice or ", ".join(f"{a} {b}" for a, b in used) if what[0] == "I" else twice or f"free: {', '.join(f'P0.{q:02d}' for q in range(32) if q not in [int(a[3:]) for a, _ in used] and q != 25)}")
for r in everything:
    if r.name == "IMU":
        q = r.solid().bounding_box()
        mid = [round((q[i] + q[i + 3]) / 2, 2) for i in range(3)]
        ok("the IMU is where the platform puts it on every collar", mid == [10.99, -9.6, 20.47], f"middle of its board at X {mid[0]}, Y {mid[1]}, Z {mid[2]}; pin row toward the ridge")

print("--- the collar on three necks")
for name, girth in bal.NECKS.items():
    n = bal.Neck(girth)
    items = assembly.collar(girth)
    # The strap is squeezed and the leads run on inside the pod, so those pairs are judged in pods.py and strapkit.py.
    solids = [(k, s) for k, s in items if k != "strap" and not k.startswith("cable")]
    # Each boot is squeezed by its own pod on purpose; pods.py limits how much.
    pairs = [(x, y) for x, y in combinations(solids, 2) if not any(k.startswith("Boot") and o in (k[4:] + "Base", k[4:] + "Shell") for k, o in ((x[0], y[0]), (y[0], x[0])))]
    bad = [(a, b, round(v, 2)) for (a, s), (b, t) in pairs if (v := (s ^ t).volume()) > 0.05]
    ok(f"{name} neck: no two parts overlap", not bad, bad or f"{len(pairs)} pairs")
    hide = assembly.neck_solid(n, 400, 0)
    # These are meant to lie on it. strapkit.py checks how the saddles press.
    bad = [(k, round(v)) for k, s in items if k not in ("strap", "PodSaddle", "ThroatSaddle", "neoprene") and (v := (s ^ hide).volume()) > 30]
    ok(f"{name} neck: only the saddles, strap and neoprene touch the hide", not bad, bad or "")
    # Where the cable passes from the bridge into each pod's boot.
    ball, end = M.sphere(1, 24).translate((0, kit.CABLE_Y, 0)), kit.pod_end(n)[0]
    a = assembly.over_nape(n, ball.translate((end, 0, float(kit.cable_height(end, n))))).bounding_box()
    b = assembly.place(n, ball.translate((-POD_X / 2 - TAIL, 0, pods.lead_z(-POD_X / 2 - TAIL))), POD_AT, RIDE + STRAP_T).bounding_box()
    off = float(np.hypot(a[0] - b[0], a[2] - b[2]))
    end = np.diff(kit.cable_fitted(n)[-2:], axis=0)[0]
    kink = float(n.at(POD_AT)[2]) - CABLE_EDGE_A - np.degrees(np.arctan2(-end[2], end[0]))
    ok(f"{name} neck: bridge and boots line up for the cable", off <= 1 and abs(kink) <= 5, f"{off:.1f} mm and {kink:+.0f} deg apart")
    off, sky = assembly.patch_view(n)
    ok(f"{name} neck: GNSS patch faces within 15 degrees of straight up and sees 90% of the sky above 10 degrees", off <= 15 and sky >= .9, f"{off:.0f} deg off, {sky:.0%}")
    by = {k: s for k, s in items if k in ("Bridge", "neoprene", "TrackerShell")}
    nose = assembly.place(n, pods.nose(), POD_AT, RIDE + STRAP_T)
    room = {"strap": min(nose.min_gap(s, 40) for k, s in items if k == "strap"), **{k: nose.min_gap(by[k], 40) for k in ("neoprene", "Bridge")}, "hide": nose.min_gap(hide, 60)}
    ok(f"{name} neck: the nose touches nothing under it", min(room.values()) >= 1.5, ", ".join(f"{k} {v:.1f}" for k, v in room.items()) + " mm away")
    top = max(s.bounding_box()[5] for k, s in items if k in ("TrackerShell", "BatteryShell"))
    print(f"     {name:6s} pods {POD_AT:.0f} mm down the strap, leaning {float(n.at(POD_AT)[2]):.0f} deg, their tops {top - n.b:+.0f} mm from the hide at the ridge")

print("--- files")
gate = subprocess.run([sys.executable, "-I", str(HERE.parents[2] / "scripts/check-stl-watertight.py"),
                       *map(str, sorted(loadout.STL.rglob("*.stl")))], capture_output=True, text=True, cwd=HERE)
ok("repository watertight gate passes on every STL", gate.returncode == 0, (gate.stdout.strip().splitlines() or [gate.stderr[-200:]])[-1])
stale = []
for k, (s, _, flip) in {**build.PARTS, **build.EXTRA}.items():
    file, now = (M(m.Mesh(a.vertices.astype("f"), a.faces.astype("uint32"))) for a in (tm.load(loadout.STL / (k + ".stl")), bed(build.printed(k, s), flip)))
    if (file - now).volume() + (now - file).volume() > 1:
        stale.append(k)
ok("STL files match the model", not stale, stale or "")

print("--- mass and balance")
sliced = list(csv.DictReader(open(HERE / "print" / "slices.csv")))
g = {r["part"]: float(r["part_only_g"]) for r in sliced if r["design"] == "R1"}
for k, s in build.RIBS.items():                                      # broken out before assembly
    g[k] -= build.grams(k, s.volume())
for name, (s, _, flip) in build.PARTS.items():                       # a collar's own shapes, by volume from the platform's sliced figure
    if loadout.OWN_SHAPE:
        old = tm.load(HERE / "stl" / (name + ".stl")).volume
        g[name] *= bed(build.printed(name, s), flip).volume / old
load = {p: sum(r.grams for r in pods.table(p)) + sum(parts.SUNDRIES[p].values()) for p in pods.PODS}
tracker, battery = (g["PodSaddle"] + g["Boot"] + g[p.title() + "Base"] + g[p.title() + "Shell"] + load[p] for p in pods.PODS)
nape = g["Bridge"] + 11 + 3                                           # 0.12 m of cable est; mastic tape est
steel = kit.throat_contents()["steel"].volume() * kit.STEEL
throat = g["ThroatSaddle"] + 7 + steel
collar = tracker + battery + nape + throat + 130                     # strap est
print(f"     tracker pod {tracker:.0f} g, battery pod {battery:.0f} g, nape {nape:.0f} g, throat {throat:.0f} g, collar {collar:.0f} g with strap (est)")
print(f"     that is {collar - 1200:+.0f} g against the 1.2 kg target")
rows = []
for name, girth in bal.NECKS.items():
    n = bal.Neck(girth)
    top = study.pods(n, POD_AT, tracker, battery, nape=nape)
    slide, back = study.trim(n, top, throat), study.firm(n, top, throat)
    heavy = study.firm(n, [(s, g * 1.05, h) for s, g, h in top], throat)
    worst = study.firm(n, [(s, g * 1.05, h) for s, g, h in top], throat * .95)
    print(f"     {name}: {worst:.0f} deg if the throat is also 5% lighter")
    rows.append([name, round(POD_AT), round(bal.tipping(n, top), 1), round(slide), round(back), round(heavy)])
    ok(f"{name} neck: is pulled home by {study.FIRM} N or more, up to a knock of 40 degrees (a chosen limit)", back >= 40, f"{back:.0f} deg, {heavy:.0f} if everything above the throat is 5% heavier; throat weight slid {slide:.0f} mm to level the pods")
with open(loadout.FOLDER / "balance.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["neck", "pod_from_ridge_mm", "top_heavy_pull_N_per_m", "throat_slide_mm", "pulled_home_up_to_deg", "same_5pct_heavier_top"])
    w.writerows(rows)

g_print = sum(g[k] * c for k, (_, c, _) in build.PARTS.items())
print(f"     printed plastic on the collar {g_print:.0f} g; tracker pod carries {load['tracker']:.0f} g and battery pod {load['battery']:.0f} g of parts (est)")
print("--- against the older designs")
span = lambda x, at: max(n.gap(at, e) for n in [bal.Neck(1070)] for e in (-x / 2, x / 2))
total = lambda d, key: sum(float(r[key]) * int(r["count"]) for r in sliced if r["design"] == d)
count = lambda d: sum(int(r["count"]) for r in sliced if r["design"] == d)
kinds = lambda d: sum(int(r["count"]) > 0 for r in sliced if r["design"] == d)
ALL = ("09D", "14C", "15A", "R1")
table = [["measure", "unit", "Dimple 09D", "Pannier 14C", "Pannier 15A", "R1 Falcon"],
         ["printed pieces", "", *map(count, ALL)],
         ["different printed parts", "", *map(kinds, ALL)],
         ["cable showing between the pods, over the three necks", "mm", "", "102 to 113", "102 to 113", " to ".join(f"{kit.cable_shown(bal.Neck(g)):.0f}" for g in (1300, 750))],
         ["pod size", "mm", "156 x 92 x 33", "76 x 124 x 30.6 and 76 x 124 x 27.0", "76 x 124 x 30.6 and 76 x 124 x 28.0", " and ".join(f"{76} x {124} x {pods.HEIGHT[p]:.1f}" for p in pods.PODS)],
         ["pod edge lift off a middle neck, without saddle and strap", "mm", "", 6.0, 6.0, round(span(76, POD_AT), 1)],
         ["filament", "g"] + [round(total(d, "grams_each")) for d in ALL],
         ["print time", "h"] + [round(total(d, "minutes_each") / 60, 1) for d in ALL],
         ["throat weight est", "g", 604, 587, 587, round(throat)],
         ["collar mass est", "g", 1365, 1288, 1286, round(collar)]]
ok("only the two hard lids have ribs to break out", set(build.RIBS) == {"TrackerShell", "BatteryShell"})
ok("10 printed pieces", count("R1") == 10 == sum(c for k, (_, c, _) in build.PARTS.items()), f"{kinds('R1')} different")
if loadout.FILE is None:
    with open(HERE / "cad" / "compare.csv", "w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(table)
for r in table:
    print("     " + " | ".join(map(str, r)))

print("PASS all nominal checks" if not failures else "FAILED: " + "; ".join(failures))
sys.exit(bool(failures))
