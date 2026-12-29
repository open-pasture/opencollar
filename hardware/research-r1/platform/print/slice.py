"""Slice the R1 platform, and Pannier 15A to 11A and Dimple 09D, one part at a time with the same P2S profiles and write
print/slices.csv. Local comparison only: no print job is saved.

    python3 -I print/slice.py <unpacked OrcaSlicer 2.4 folder> [design ...]

Name designs, such as R1, to slice only those and keep the other rows.

Settings follow hardware/alpha/BUILD.md: 0.20 mm layers, 4 walls, 15 % infill,
10 % for the 09D Body. Supports are on only for the parts whose guide asks for them.
TPU parts of 14A to 15A use the generic TPU profile. The break-out ribs of the lids of 14B, 14C and 15A are in their files and in these figures. The older designs' TPU parts were sliced as PETG, a stand-in.
batch.py slices full plates for the five R1 collars.
"""
import csv
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import zipfile

HERE = Path(__file__).resolve().parent
OLD = Path.home() / "OpenCollar-crest10" / "hardware"          # the older designs are not in this folder
STL = {"R1": HERE.parent / "stl", "15A": OLD / "pannier15" / "stl", "14C": OLD / "pannier14c" / "stl", "14B": OLD / "pannier14b" / "stl", "14A": OLD / "pannier14" / "stl", "13A": OLD / "pannier13" / "stl", "12A": OLD / "pannier12" / "stl", "11A": OLD / "pannier" / "stl", "09D": OLD / "alpha" / "stl"}
JOBS = [  # design, part, count, infill, supports
    *[("R1", k, n, 15, 0) for k, n in (
        ("TrackerBase", 1), ("TrackerShell", 1), ("BatteryBase", 1), ("BatteryShell", 1), ("PanelRail", 4), ("PanelEnd", 4), ("PodSaddle", 2), ("ThroatSaddle", 1),
        ("Bridge", 1), ("Boot", 2),
        ("coupons/SealCornerBase", 0), ("coupons/SealCornerShell", 0), ("coupons/NoseSlot", 0),
        ("tools/PadTemplate", 0), ("tools/BootSpacer750", 0), ("tools/BootSpacer1070", 0), ("tools/BootSpacer1300", 0))],
    *[("15A", k, n, 15, 0) for k, n in (
        ("TrackerBase", 1), ("TrackerShell", 1), ("BatteryBase", 1), ("BatteryShell", 1), ("PodSaddle", 2), ("ThroatSaddle", 1),
        ("Bridge", 1), ("Boot", 2),
        ("coupons/SealCornerBase", 0), ("coupons/SealCornerShell", 0), ("coupons/TrayCorner", 0), ("coupons/NoseSlot", 0),
        ("tools/PadTemplate", 0), ("tools/BootSpacer750", 0), ("tools/BootSpacer1070", 0), ("tools/BootSpacer1300", 0))],
    *[("14C", k, n, 15, 0) for k, n in (
        ("TrackerBase", 1), ("TrackerShell", 1), ("BatteryBase", 1), ("BatteryShell", 1), ("PodSaddle", 2), ("ThroatSaddle", 1),
        ("PatchCap", 1), ("Bridge", 1), ("BootTracker", 1), ("BootBattery", 1),
        ("coupons/SealCornerBase", 0), ("coupons/SealCornerShell", 0), ("coupons/TrayCorner", 0),
        ("tools/PadTemplate", 0), ("tools/BootSpacer750", 0), ("tools/BootSpacer1070", 0), ("tools/BootSpacer1300", 0))],
    *[("14B", k, n, 15, 0) for k, n in (
        ("TrackerBase", 1), ("TrackerShell", 1), ("BatteryBase", 1), ("BatteryShell", 1), ("PodSaddle", 2), ("ThroatSaddle", 1),
        ("Bridge", 1), ("BootTracker", 1), ("BootBattery", 1),
        ("coupons/SealCornerBase", 0), ("coupons/SealCornerShell", 0), ("coupons/TrayCorner", 0),
        ("tools/PadTemplate", 0), ("tools/BootSpacer750", 0), ("tools/BootSpacer1070", 0), ("tools/BootSpacer1300", 0))],
    *[("14A", k, n, 15, 0) for k, n in (
        ("TrackerBase", 1), ("TrackerShell", 1), ("BatteryBase", 1), ("BatteryShell", 1), ("PanelFrame", 2), ("PodSaddle", 2),
        ("ThroatShoe", 1), ("ThroatSaddle", 1), ("PatchCap", 1), ("Bridge", 1), ("BootTracker", 1), ("BootBattery", 1),
        ("coupons/SealCornerBase", 0), ("coupons/SealCornerShell", 0),
        ("tools/PadTemplate", 0), ("tools/BootSpacer750", 0), ("tools/BootSpacer1070", 0), ("tools/BootSpacer1300", 0))],
    *[("13A", k, n, 15, 0) for k, n in (
        ("TrackerBase", 1), ("TrackerShell", 1), ("BatteryBase", 1), ("BatteryShell", 1), ("PanelFrame", 2), ("PodSaddle", 2),
        ("ThroatShoe", 1), ("ThroatSaddle", 1), ("PatchCap", 1), ("Bridge", 1), ("coupons/SealCornerBase", 0), ("coupons/SealCornerShell", 0))],
    *[("12A", k, n, 15, 0) for k, n in (
        ("TrackerBase", 1), ("TrackerShell", 1), ("BatteryBase", 1), ("BatteryShell", 1), ("PanelFrame", 2), ("PodSaddle", 2),
        ("ThroatShoe", 1), ("ThroatSaddle", 1), ("NapePad", 1), ("NapeKeeper", 2), ("CableCover", 1), ("CableCoverB", 1))],
    *[("11A", k, n, 15, 0) for k, n in (
        ("PodBody", 2), ("PodLid", 2), ("PodSaddle", 2), ("PatchShelf", 1), ("Bridge", 2), ("ThroatShoe", 1), ("ThroatSaddle", 1))],
    ("09D", "Body", 3, 10, 1), ("09D", "A", 1, 15, 1), ("09D", "B", 1, 15, 0), ("09D", "C", 1, 15, 0),
    ("09D", "Plate", 3, 15, 0), ("09D", "Cassette", 1, 15, 1),
]
SOURCES = {"machine": "Bambu Lab P2S 0.4 nozzle", "process": "0.20mm Standard @BBL P2S", "filament": "Generic PETG @BBL P2S", "tpu": "Generic TPU @BBL P2S"}
TPU = {"Bridge", "Boot", "BootTracker", "BootBattery"}   # of 14A to 15A


def flatten(root, kind):
    index = {p.stem: p for p in (root / {"tpu": "filament"}.get(kind, kind)).rglob("*.json")}

    def load(name):
        d = json.loads(index[name].read_text())
        return {**(load(d["inherits"]) if d.get("inherits") else {}), **d}

    d = load(SOURCES[kind])
    d.pop("inherits", None)
    # The CLI matches presets through the printer's system parent.
    d.update({"from": "User", "name": f"OpenCollar {kind}", "is_custom_defined": "0"})
    if kind == "machine":
        d["inherits"] = SOURCES["machine"]
    else:
        d.update({"compatible_printers": [SOURCES["machine"]], "compatible_printers_condition": ""})
    return d


def seconds(text):
    return sum(int(n) * {"d": 86400, "h": 3600, "m": 60, "s": 1}[u] for n, u in re.findall(r"(\d+)([dhms])", text))


def run(orca, tmp, base, stl, infill, support, filament="filament", copies=1):
    """Filament grams and minutes for one part, or for one plate of copies. None if they do not fit on one plate."""
    process = {**base, "wall_loops": "4", "sparse_infill_density": f"{infill}%", "enable_support": str(support),
               "support_type": "tree(auto)", "curr_bed_type": "Textured PEI Plate", "brim_type": "no_brim"}
    (tmp / "process.json").write_text(json.dumps(process))
    p = subprocess.run([str(orca / "AppRun"), "--load-settings", f"{tmp}/machine.json;{tmp}/process.json",
                        "--load-filaments", f"{tmp}/{filament}.json", "--arrange", "1", "--orient", "0", "--slice", "0",
                        "--outputdir", str(tmp), "--export-3mf", "job.3mf", *[str(stl)] * copies], capture_output=True, text=True)
    job = tmp / "job.3mf"
    if not job.exists():
        sys.exit(f"{stl.name}: slicer failed\n{p.stdout[-1500:]}{p.stderr[-1500:]}")
    with zipfile.ZipFile(job) as z:
        plates = [n for n in z.namelist() if n.endswith(".gcode")]
        g = z.read(plates[0]).decode(errors="replace")
    job.unlink()
    if len(plates) > 1:
        return None
    t = seconds(re.search(r"total estimated time: ([^\n;]+)", g).group(1))
    return float(re.search(r"filament used \[g\] *= *([\d.]+)", g).group(1)), t / 60


def main(orca, *only):
    orca = Path(orca).resolve()
    root = orca / "resources/profiles/BBL"
    rows, out = [], HERE / "slices.csv"
    if only:
        with open(out) as f:
            kept = [r for r in csv.reader(f)][1:]
        rows = [[*r[:2], *map(int, r[2:5]), float(r[5]), int(r[6]), float(r[7])] for r in kept if r[0] not in only]
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for kind in SOURCES:
            (tmp / f"{kind}.json").write_text(json.dumps(flatten(root, kind)))
        base = json.loads((tmp / "process.json").read_text())
        for design, part, count, infill, support in (j for j in JOBS if not only or j[0] in only):
            stl = STL[design] / (part + ".stl")
            grams, minutes = run(orca, tmp, base, stl, infill, support, "tpu" if design in ("14A", "14B", "14C", "15A", "R1") and part in TPU else "filament")
            worn = run(orca, tmp, base, stl, infill, 0)[0] if support else grams
            rows.append([design, part, count, infill, support, round(grams, 1), round(minutes), round(worn, 1)])
            print(rows[-1], flush=True)
    with open(out, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("design part count infill_pct supports grams_each minutes_each part_only_g".split())
        w.writerows(rows)
    for d in STL:
        g, t = (sum(r[2] * r[i] for r in rows if r[0] == d) for i in (5, 6))
        print(f"{d}: {g:.0f} g, {t // 60} h {t % 60:02d} min")


if __name__ == "__main__":
    main(*sys.argv[1:])
