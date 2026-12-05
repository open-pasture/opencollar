#!/usr/bin/env python3
"""Check binary STL exports under hardware/ for watertightness and mesh health.

    python3 -I scripts/check-stl-watertight.py
    python3 -I scripts/check-stl-watertight.py --base origin/main
    python3 -I scripts/check-stl-watertight.py --strict
    python3 -I scripts/check-stl-watertight.py path/to/part.stl ...

Matches the topology checks in hardware/common/cad/lib/oc.py (quantized edge
manifoldness at 1e-4 mm, zero-area faces < 1e-8 mm^2, outward signed volume > 0)
without needing Blender, so CI catches non-manifold or degenerate STLs on every PR.

Pre-PR-#16 legacy STLs that predate oc.check_stl_watertight() sit in
LEGACY_ALLOWLIST as a strict ratchet: any new STL, any active print STL, and any
STL modified since --base must pass unconditionally; once an allowlisted file is
fixed or removed, remove it from LEGACY_ALLOWLIST.
"""

import argparse
import math
import os
import struct
import subprocess
import sys
from collections import Counter

QUANTIZE_MM = 1e-4
ZERO_AREA_MM2 = 1e-8

# Pre-existing STLs exported before PR #16 added oc.prepare_for_export() /
# oc.check_stl_watertight(). Do not add new entries; fix and remove them instead.
LEGACY_ALLOWLIST = frozenset({
    "hardware/common/stl/seal_box/seal_box_lid.stl",
    "hardware/common/stl/top_unit/top_unit_base.stl",
    "hardware/common/stl/top_unit/top_unit_lid.stl",
    "hardware/rook/stl/alt_pods_unapproved/node_v1_pod_battery/node_pod_battery_base.stl",
    "hardware/rook/stl/alt_pods_unapproved/node_v1_pod_battery/node_pod_battery_lid.stl",
    "hardware/rook/stl/alt_pods_unapproved/node_v1_pod_cue/node_pod_clamp_bar.stl",
    "hardware/rook/stl/alt_pods_unapproved/node_v1_pod_cue/node_pod_cue_lid.stl",
    "hardware/rook/stl/node_v1_cw/node_cw_lid.stl",
    "hardware/rook/stl/node_v1_cw/node_cw_tub.stl",
})


def check_stl(path):
    """Return a dict of mesh metrics and a list of human-readable defects."""
    with open(path, "rb") as f:
        data = f.read()
    if len(data) < 84:
        return {"faces": 0, "bad_edges": -1, "zero_area": 0, "volume_mm3": 0.0,
                "defects": [f"truncated STL ({len(data)} bytes < 84)"]}

    n_faces = struct.unpack_from("<I", data, 80)[0]
    expected_len = 84 + 50 * n_faces
    if n_faces == 0:
        return {"faces": 0, "bad_edges": -1, "zero_area": 0, "volume_mm3": 0.0,
                "defects": ["STL has 0 triangles"]}
    if len(data) != expected_len:
        return {"faces": n_faces, "bad_edges": -1, "zero_area": 0, "volume_mm3": 0.0,
                "defects": [f"not a valid binary STL (size {len(data)} != expected {expected_len})"]}

    edges = Counter()
    zero_area = 0
    vol6 = 0.0
    inv_q = 1.0 / QUANTIZE_MM
    off = 84
    unpack = struct.Struct("<12fH").unpack_from

    for _ in range(n_faces):
        vals = unpack(data, off)
        off += 50
        v0 = (vals[3], vals[4], vals[5])
        v1 = (vals[6], vals[7], vals[8])
        v2 = (vals[9], vals[10], vals[11])

        vol6 += (
            v0[0] * (v1[1] * v2[2] - v1[2] * v2[1])
            + v0[1] * (v1[2] * v2[0] - v1[0] * v2[2])
            + v0[2] * (v1[0] * v2[1] - v1[1] * v2[0])
        )

        ax, ay, az = v1[0] - v0[0], v1[1] - v0[1], v1[2] - v0[2]
        bx, by, bz = v2[0] - v0[0], v2[1] - v0[1], v2[2] - v0[2]
        cx = ay * bz - az * by
        cy = az * bx - ax * bz
        cz = ax * by - ay * bx
        if 0.5 * math.sqrt(cx * cx + cy * cy + cz * cz) < ZERO_AREA_MM2:
            zero_area += 1

        q0 = (round(v0[0] * inv_q), round(v0[1] * inv_q), round(v0[2] * inv_q))
        q1 = (round(v1[0] * inv_q), round(v1[1] * inv_q), round(v1[2] * inv_q))
        q2 = (round(v2[0] * inv_q), round(v2[1] * inv_q), round(v2[2] * inv_q))
        for ka, kb in ((q0, q1), (q1, q2), (q2, q0)):
            edges[(ka, kb) if ka < kb else (kb, ka)] += 1

    open_edges = sum(1 for c in edges.values() if c == 1)
    multi_edges = sum(1 for c in edges.values() if c > 2)
    bad_edges = open_edges + multi_edges
    vol = vol6 / 6.0

    defects = []
    if bad_edges:
        defects.append(f"bad_edges={bad_edges} (open={open_edges}, multi={multi_edges})")
    if zero_area:
        defects.append(f"zero_area_faces={zero_area}")
    if vol <= 0.0:
        defects.append(f"signed_volume={vol:.3f} mm^3 (normals inverted or empty)")

    return {
        "faces": n_faces,
        "bad_edges": bad_edges,
        "zero_area": zero_area,
        "volume_mm3": vol,
        "defects": defects,
    }


def repo_root():
    return subprocess.check_output(
        ["git", "rev-parse", "--show-toplevel"], text=True
    ).strip()


def find_hardware_stls(root):
    stls = []
    hw = os.path.join(root, "hardware")
    for dirpath, dirnames, filenames in os.walk(hw):
        dirnames.sort()
        for name in sorted(filenames):
            if name.lower().endswith(".stl"):
                rel = os.path.relpath(os.path.join(dirpath, name), root)
                stls.append(rel.replace(os.sep, "/"))
    return stls


def changed_stls(root, base):
    if not base or set(base) == {"0"}:
        return set()
    probe = subprocess.run(
        ["git", "-C", root, "rev-parse", "--verify", "--quiet", f"{base}^{{commit}}"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    if probe.returncode != 0:
        return set()
    out = subprocess.check_output(
        ["git", "-C", root, "diff", "--name-only", "--diff-filter=AM", f"{base}...HEAD", "--", "*.stl"],
        text=True,
    )
    return {line.strip() for line in out.splitlines() if line.strip()}


def main(argv):
    parser = argparse.ArgumentParser(description="Verify binary STL exports are watertight.")
    parser.add_argument("--base", help="Git ref to diff against; any STL added/modified since --base must pass even if allowlisted.")
    parser.add_argument("--strict", action="store_true", help="Ignore LEGACY_ALLOWLIST and require every STL to pass.")
    parser.add_argument("paths", nargs="*", help="Specific STL files to check (default: all hardware/**/*.stl).")
    args = parser.parse_args(argv)

    root = repo_root()
    if args.paths:
        checked = []
        failed = 0
        for p in args.paths:
            res = check_stl(p)
            checked.append(p)
            if res["defects"]:
                detail = ", ".join(res["defects"])
                print(
                    f"::error file={p}::{p} is not watertight ({detail}). "
                    "Clean the mesh with oc.prepare_for_export() / oc.finish() before re-exporting."
                )
                failed += 1
        print(f"STL watertight check: {len(checked)} checked, {failed} failed")
        return 1 if failed else 0

    stls = find_hardware_stls(root)
    stl_set = set(stls)
    touched = changed_stls(root, args.base) if args.base else set()

    failed = 0
    grandfathered = 0
    for rel in stls:
        res = check_stl(os.path.join(root, rel))
        in_legacy = (not args.strict) and (rel in LEGACY_ALLOWLIST) and (rel not in touched)
        if res["defects"]:
            if in_legacy:
                grandfathered += 1
                continue
            detail = ", ".join(res["defects"])
            print(
                f"::error file={rel}::{rel} is not watertight ({detail}). "
                "Clean the mesh with oc.prepare_for_export() / oc.finish() before re-exporting."
            )
            failed += 1
        elif (not args.strict) and (rel in LEGACY_ALLOWLIST):
            print(
                f"::error file={rel}::{rel} is now watertight; remove it from LEGACY_ALLOWLIST in scripts/check-stl-watertight.py."
            )
            failed += 1

    if not args.strict:
        for stale in sorted(LEGACY_ALLOWLIST - stl_set):
            print(
                f"::error file=scripts/check-stl-watertight.py::{stale} no longer exists; "
                "remove it from LEGACY_ALLOWLIST in scripts/check-stl-watertight.py."
            )
            failed += 1

    print(
        f"STL watertight check: {len(stls)} checked, "
        f"{len(stls) - failed - grandfathered} watertight, "
        f"{grandfathered} legacy allowlisted, {failed} failed"
    )
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
