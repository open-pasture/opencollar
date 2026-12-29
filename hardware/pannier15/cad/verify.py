"""Check the whole Pannier 15A collar and compare it with 14C, 14A and the older designs.

    python -B verify.py        about 3 minutes, exits 1 if any limit is broken

Runs the pod and strap part checks, then the parts together on three neck
sizes. Geometry is nominal: no shrinkage, warp or wear. Masses marked est are
not measured. Balance is a model without friction. Nothing here is evidence of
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


print("--- pods.py")
ok("every pod check", pods.check())
print("--- strapkit.py")
ok("every strap part check", not kit.main())

print("--- the collar on three necks")
for name, girth in bal.NECKS.items():
    n = bal.Neck(girth)
    items = assembly.collar(girth)
    # The strap is squeezed and the leads run on inside the pod, so those pairs are judged in pods.py and strapkit.py.
    solids = [(k, s) for k, s in items if k not in ("strap", "cable")]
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
gate = subprocess.run([sys.executable, "-I", str(HERE.parents[1] / "scripts/check-stl-watertight.py"),
                       *map(str, sorted((HERE / "stl").rglob("*.stl")))], capture_output=True, text=True, cwd=HERE)
ok("repository watertight gate passes on every STL", gate.returncode == 0, (gate.stdout.strip().splitlines() or [gate.stderr[-200:]])[-1])
stale = []
for k, (s, _, flip) in {**build.PARTS, **build.EXTRA}.items():
    file, now = (M(m.Mesh(a.vertices.astype("f"), a.faces.astype("uint32"))) for a in (tm.load(HERE / "stl" / (k + ".stl")), bed(build.printed(k, s), flip)))
    if (file - now).volume() + (now - file).volume() > 1:
        stale.append(k)
ok("STL files match the model", not stale, stale or "")

print("--- mass and balance")
sliced = list(csv.DictReader(open(HERE / "print" / "slices.csv")))
g = {r["part"]: float(r["part_only_g"]) for r in sliced if r["design"] == "15A"}
for k, s in build.RIBS.items():                                      # broken out before assembly
    g[k] -= build.grams(k, s.volume())
each = g["PodSaddle"] + 31.6 + 2.85 + 6 + 14      # panel, buzzer, haptic and motor est, screws, nuts and O-ring est
tracker = g["Boot"] + g["TrackerBase"] + g["TrackerShell"] + each + 20 + 40 + 8 + 15 + 3  # Kit; carrier, M10S and IMU est; LTE and pigtail est; patch est; tape and silicone est
battery = g["Boot"] + g["BatteryBase"] + g["BatteryShell"] + each + 155 + 8      # Adafruit 353; fuse, NTC, plugs and wiring est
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
with open(HERE / "cad" / "balance.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["neck", "pod_from_ridge_mm", "top_heavy_pull_N_per_m", "throat_slide_mm", "pulled_home_up_to_deg", "same_5pct_heavier_top"])
    w.writerows(rows)

print("--- against the older designs")
span = lambda x, at: max(n.gap(at, e) for n in [bal.Neck(1070)] for e in (-x / 2, x / 2))
total = lambda d, key: sum(float(r[key]) * int(r["count"]) for r in sliced if r["design"] == d)
count = lambda d: sum(int(r["count"]) for r in sliced if r["design"] == d)
kinds = lambda d: sum(int(r["count"]) > 0 for r in sliced if r["design"] == d)
ALL = ("09D", "14A", "14C", "15A")
table = [["measure", "unit", "Dimple 09D", "Pannier 14A", "Pannier 14C", "Pannier 15A"],
         ["printed pieces", "", *map(count, ALL)],
         ["different printed parts", "", *map(kinds, ALL)],
         ["cable showing between the pods, over the three necks", "mm", "", "102 to 113", "102 to 113", " to ".join(f"{kit.cable_shown(bal.Neck(g)):.0f}" for g in (1300, 750))],
         ["pod size", "mm", "156 x 92 x 33", "76 x 124 x 30.0 and 76 x 124 x 26.4", "76 x 124 x 30.6 and 76 x 124 x 27.0", " and ".join(f"{76} x {124} x {pods.HEIGHT[p]:.1f}" for p in pods.PODS)],
         ["pod edge lift off a middle neck, without saddle and strap", "mm", "", 6.0, 6.0, round(span(76, POD_AT), 1)],
         ["filament", "g"] + [round(total(d, "grams_each")) for d in ALL],
         ["print time", "h"] + [round(total(d, "minutes_each") / 60, 1) for d in ALL],
         ["throat weight est", "g", 604, 562, 587, round(throat)],
         ["collar mass est", "g", 1365, 1257, 1288, round(collar)]]
ok("only the two hard lids have ribs to break out", set(build.RIBS) == {"TrackerShell", "BatteryShell"})
ok("10 printed pieces", count("15A") == 10 == sum(c for k, (_, c, _) in build.PARTS.items()), f"{kinds('15A')} different")
with open(HERE / "cad" / "compare.csv", "w", newline="") as f:
    csv.writer(f, lineterminator="\n").writerows(table)
for r in table:
    print("     " + " | ".join(map(str, r)))

print("PASS all nominal checks" if not failures else "FAILED: " + "; ".join(failures))
sys.exit(bool(failures))
