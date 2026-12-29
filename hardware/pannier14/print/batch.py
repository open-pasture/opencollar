"""Slice full plates of Pannier 14A for a batch and write print/batch.csv. No print job is saved.

    python3 -I print/batch.py <unpacked OrcaSlicer 2.4 folder> [collars, default 20]

Every plate holds one kind of part, so a failed plate costs one kind. The plate
sizes below are the most that OrcaSlicer's own arranging puts on one P2S plate.
"""
import csv
import importlib.util
import json
from pathlib import Path
import sys
import tempfile

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("slicing", HERE / "slice.py")     # -I leaves this folder off the path
slicing = importlib.util.module_from_spec(spec)
spec.loader.exec_module(slicing)
FULL = {"TrackerBase": 6, "TrackerShell": 6, "BatteryBase": 6, "BatteryShell": 6, "PanelFrame": 6, "PodSaddle": 8, "ThroatShoe": 6,
        "ThroatSaddle": 9, "PatchCap": 20, "Bridge": 8, "BootTracker": 20, "BootBattery": 20}
SPARE = {"BootTracker": 4, "BootBattery": 4}


def main(orca, collars=20):
    orca, collars = Path(orca).resolve(), int(collars)
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for kind in slicing.SOURCES:
            (tmp / f"{kind}.json").write_text(json.dumps(slicing.flatten(orca / "resources/profiles/BBL", kind)))
        base = json.loads((tmp / "process.json").read_text())
        for _, part, each, infill, support in (j for j in slicing.JOBS if j[0] == "14A" and j[2]):
            left, n = each * collars + SPARE.get(part, 0), FULL[part]
            fil, stl = "tpu" if part in slicing.TPU else "filament", slicing.STL["14A"] / (part + ".stl")
            while left:
                n = min(n, left)
                got = slicing.run(orca, tmp, base, stl, infill, support, fil, n)
                if not got:
                    n -= 1                                        # did not fit
                    continue
                rows.append([part, "TPU" if fil == "tpu" else "PETG", n, left // n, round(got[0]), round(got[1])])
                print(rows[-1], flush=True)
                left %= n
    with open(HERE / "batch.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("part material on_plate plates grams_a_plate minutes_a_plate".split())
        w.writerows(rows)
    plates, t = sum(r[3] for r in rows), sum(r[3] * r[5] for r in rows)
    print(f"{collars} collars: {plates} plates, {t / 60:.0f} h, " + ", ".join(
        f"{k} {sum(r[3] * r[4] for r in rows if r[1] == k):.0f} g" for k in ("PETG", "TPU")))


if __name__ == "__main__":
    main(*sys.argv[1:])
