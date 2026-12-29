"""Check the whole Pannier 12A collar and compare it with 11A and Dimple 09D.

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
from spec import CABLE_EDGE_Z, POD_X, RIDE, SITE, STRAP_T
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
    solids = [(k, s) for k, s in items if k not in ("strap", "cable", "coax")]
    bad = [(a, b, round(v, 2)) for (a, s), (b, t) in combinations(solids, 2) if (v := (s ^ t).volume()) > 0.05]
    ok(f"{name} neck: no two parts overlap", not bad, bad or f"{len(solids) * (len(solids) - 1) // 2} pairs")
    hide = assembly.neck_solid(n, 400, 0)
    # These are meant to lie on it. strapkit.py checks how the saddles press.
    bad = [(k, round(v)) for k, s in items if k not in ("strap", "PodSaddle", "ThroatSaddle") and (v := (s ^ hide).volume()) > 30]
    ok(f"{name} neck: only the saddles and strap touch the hide", not bad, bad or "")
    # Where the cable passes from the cover to the groove under each pod.
    ball, edge = M.sphere(1, 24), kit.pod_edge(girth)
    a = assembly.wrap(n, ball.translate((edge, 0, kit.BORE_Z - kit.dip(0, girth)))).bounding_box()
    b = assembly.place(n, ball.translate((-POD_X / 2, 0, CABLE_EDGE_Z)), SITE * girth, RIDE + STRAP_T).bounding_box()
    off = float(np.hypot(a[0] - b[0], a[2] - b[2]))
    ok(f"{name} neck: cover and groove line up for the cable", off <= 2, f"{off:.1f} mm apart")
    top = max(s.bounding_box()[5] for k, s in items if k in ("TrackerShell", "BatteryShell", "PanelFrame"))
    print(f"     {name:6s} pods {SITE * girth:.0f} mm down the strap, their tops {n.b - top:.0f} mm below the hide at the ridge")

print("--- files")
gate = subprocess.run([sys.executable, "-I", str(HERE.parents[1] / "scripts/check-stl-watertight.py"),
                       *map(str, sorted((HERE / "stl").rglob("*.stl")))], capture_output=True, text=True, cwd=HERE)
ok("repository watertight gate passes on every STL", gate.returncode == 0, (gate.stdout.strip().splitlines() or [gate.stderr[-200:]])[-1])
stale = []
for k, (s, _, flip) in {**build.PARTS, **{"coupons/" + k: v for k, v in pods.coupons().items()}}.items():
    file, now = (M(m.Mesh(a.vertices.astype("f"), a.faces.astype("uint32"))) for a in (tm.load(HERE / "stl" / (k + ".stl")), bed(s, flip)))
    if (file - now).volume() + (now - file).volume() > 1:
        stale.append(k)
ok("STL files match the model", not stale, stale or "")

print("--- mass and balance")
sliced = list(csv.DictReader(open(HERE / "print" / "slices.csv")))
g = {r["part"]: float(r["part_only_g"]) for r in sliced if r["design"] == "12A"}
each = g["PanelFrame"] + g["PodSaddle"] + 31.6 + 2.85 + 6 + 14      # panel, buzzer, haptic and motor est, screws, inserts and cord est
tracker = g["TrackerBase"] + g["TrackerShell"] + each + 20 + 40 + 8  # Kit; carrier, M10S and IMU est; LTE and pigtail est
battery = g["BatteryBase"] + g["BatteryShell"] + each + 155 + 5      # Adafruit 353; fuse, NTC and wiring est
nape = g["NapePad"] + 2 * g["NapeKeeper"] + g["CableCover"] + g["CableCoverB"] + 15 + 30 + 6     # patch est; cable and coax est; silicone est
steel = kit.throat_contents()["steel"].volume() * kit.STEEL
throat = g["ThroatShoe"] + g["ThroatSaddle"] + 6 + steel
collar = tracker + battery + nape + throat + 130                     # strap est
print(f"     tracker pod {tracker:.0f} g, battery pod {battery:.0f} g, nape {nape:.0f} g, throat {throat:.0f} g, collar {collar:.0f} g with strap (est)")
ok("collar meets the 1.2 kg target", collar <= 1200, f"{collar:.0f} g")
rows = []
for name, girth in bal.NECKS.items():
    n = bal.Neck(girth)
    top = study.pods(n, SITE, tracker, battery)
    slide, back = study.trim(n, top, throat), study.recover(n, top, throat)
    rows.append([name, round(SITE * girth), round(bal.tipping(n, top), 1), round(slide), round(back)])
    ok(f"{name} neck: comes back from a knock of 60 degrees or more", back >= 60, f"{back:.0f} deg, throat weight slid {slide:.0f} mm to level the pods")
with open(HERE / "cad" / "balance.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["neck", "pod_from_ridge_mm", "top_heavy_pull_N_per_m", "throat_slide_mm", "comes_back_from_deg"])
    w.writerows(rows)

print("--- against the older designs")
span = lambda x, at: max(n.gap(at, e) for n in [bal.Neck(1070)] for e in (-x / 2, x / 2))
total = lambda d, key: sum(float(r[key]) * int(r["count"]) for r in sliced if r["design"] == d)
table = [["measure", "unit", "Dimple 09D", "Pannier 11A", "Pannier 12A"],
         ["pod size", "mm", "156 x 92 x 33", "152 x 90 x 32", " and ".join(f"{76} x {124} x {pods.HEIGHT[p]:.0f}" for p in pods.PODS)],
         ["both pods, volume of their outlines", "cm3", "", round(2 * 15.2 * 9 * 3.22), round(sum(7.6 * 12.4 * pods.HEIGHT[p] / 10 for p in pods.PODS))],
         ["pod edge lift off a middle neck, without saddle and strap", "mm", "", round(span(152, 135), 1), round(span(76, SITE * 1070), 1)],
         ["filament", "g"] + [round(total(d, "grams_each")) for d in ("09D", "11A", "12A")],
         ["print time", "h"] + [round(total(d, "minutes_each") / 60, 1) for d in ("09D", "11A", "12A")],
         ["throat weight est", "g", 604, 568, round(throat)],
         ["collar mass est", "g", 1365, 1360, round(collar)]]
with open(HERE / "cad" / "compare.csv", "w", newline="") as f:
    csv.writer(f, lineterminator="\n").writerows(table)
for r in table:
    print("     " + " | ".join(map(str, r)))

print("PASS all nominal checks" if not failures else "FAILED: " + "; ".join(failures))
sys.exit(bool(failures))
