#!/usr/bin/env python3
"""Check that active Rook print STLs sit flat on the print bed at z = 0.

    python3 -I scripts/check-stl-print-bed.py
    python3 -I scripts/check-stl-print-bed.py --ref <git-ref>
    python3 -I scripts/check-stl-print-bed.py path/to/part.stl ...

Active Rook STLs under hardware/rook/stl/ (excluding alt_pods_unapproved/) are
exported ready to slice with their print face flat at z = 0 (see
hardware/rook/print/slice_node_v1.sh). This catches protruding underside
features (e.g. locating pins below z = 0 in #14) and STLs exported in assembly
world poses instead of print orientation, without needing Blender.
"""

import argparse
import math
import os
import struct
import subprocess
import sys

Z_TOL_MM = 0.05
BED_PLANE_TOL_MM = 0.05
MIN_BED_RATIO = 0.15  # >= 15% of XY bounding-box area resting on z_min


def analyze_stl_bytes(data):
    if len(data) < 84:
        return {"defects": [f"truncated STL ({len(data)} bytes < 84)"]}
    n_faces = struct.unpack_from("<I", data, 80)[0]
    expected_len = 84 + 50 * n_faces
    if n_faces == 0:
        return {"defects": ["STL has 0 triangles"]}
    if len(data) != expected_len:
        return {"defects": [f"not a valid binary STL (size {len(data)} != expected {expected_len})"]}

    unpack = struct.Struct("<12fH").unpack_from
    xmin = ymin = zmin = math.inf
    xmax = ymax = zmax = -math.inf
    tris = []
    off = 84
    for _ in range(n_faces):
        vals = unpack(data, off)
        off += 50
        v0 = (vals[3], vals[4], vals[5])
        v1 = (vals[6], vals[7], vals[8])
        v2 = (vals[9], vals[10], vals[11])
        for x, y, z in (v0, v1, v2):
            if x < xmin:
                xmin = x
            if x > xmax:
                xmax = x
            if y < ymin:
                ymin = y
            if y > ymax:
                ymax = y
            if z < zmin:
                zmin = z
            if z > zmax:
                zmax = z
        tris.append((v0, v1, v2))

    bed_area = 0.0
    z_cut = zmin + BED_PLANE_TOL_MM
    for v0, v1, v2 in tris:
        if v0[2] <= z_cut and v1[2] <= z_cut and v2[2] <= z_cut:
            ax, ay, az = v1[0] - v0[0], v1[1] - v0[1], v1[2] - v0[2]
            bx, by, bz = v2[0] - v0[0], v2[1] - v0[1], v2[2] - v0[2]
            cx = ay * bz - az * by
            cy = az * bx - ax * bz
            cz = ax * by - ay * bx
            bed_area += 0.5 * math.sqrt(cx * cx + cy * cy + cz * cz)

    dx = xmax - xmin
    dy = ymax - ymin
    footprint = dx * dy
    ratio = (bed_area / footprint) if footprint > 0.0 else 0.0

    defects = []
    if abs(zmin) > Z_TOL_MM:
        defects.append(f"z_min={zmin:.3f} mm (expected 0.000 ± {Z_TOL_MM:.2f} mm)")
    if ratio < MIN_BED_RATIO:
        defects.append(
            f"bed_area={bed_area:.1f} mm^2 ({ratio * 100:.1f}% of {dx:.1f}x{dy:.1f} mm footprint, "
            f"minimum {MIN_BED_RATIO * 100:.0f}%)"
        )

    return {
        "zmin": zmin,
        "dx": dx,
        "dy": dy,
        "dz": zmax - zmin,
        "bed_area": bed_area,
        "bed_ratio": ratio,
        "defects": defects,
    }


def repo_root():
    return subprocess.check_output(
        ["git", "rev-parse", "--show-toplevel"], text=True
    ).strip()


def find_active_rook_stls(root, ref):
    if ref:
        out = subprocess.check_output(
            ["git", "-C", root, "ls-tree", "-r", "--name-only", ref], text=True
        )
        candidates = out.splitlines()
    else:
        candidates = []
        base = os.path.join(root, "hardware", "rook", "stl")
        if os.path.isdir(base):
            for dirpath, dirnames, filenames in os.walk(base):
                dirnames.sort()
                for name in sorted(filenames):
                    rel = os.path.relpath(os.path.join(dirpath, name), root).replace(os.sep, "/")
                    candidates.append(rel)
    return sorted(
        rel for rel in candidates
        if rel.startswith("hardware/rook/stl/")
        and rel.lower().endswith(".stl")
        and "/alt_pods_unapproved/" not in rel
    )


def read_bytes(root, ref, path):
    if ref:
        return subprocess.check_output(["git", "-C", root, "show", f"{ref}:{path}"])
    full = path if os.path.isabs(path) else os.path.join(root, path)
    with open(full, "rb") as f:
        return f.read()


def main(argv):
    parser = argparse.ArgumentParser(
        description="Verify active Rook print STLs sit flat on the print bed at z = 0."
    )
    parser.add_argument("--ref", help="Git commit/ref to check instead of the working tree.")
    parser.add_argument("paths", nargs="*", help="Specific STL paths to check (repo-relative when --ref is set).")
    args = parser.parse_args(argv)

    root = repo_root()
    targets = list(args.paths) if args.paths else find_active_rook_stls(root, args.ref)
    failed = 0
    for rel in targets:
        res = analyze_stl_bytes(read_bytes(root, args.ref, rel))
        if res["defects"]:
            detail = "; ".join(res["defects"])
            print(
                f"::error file={rel}::{rel} does not sit flat on the print bed ({detail}). "
                "Orient the part's print face flat at z = 0 (with no underside protrusions) in CAD before re-exporting."
            )
            failed += 1

    print(
        f"STL print-bed check: {len(targets)} checked, "
        f"{len(targets) - failed} flat at z=0, {failed} failed"
    )
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
