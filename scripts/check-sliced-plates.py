#!/usr/bin/env python3
"""Check that every committed sliced plate prints the STLs committed today.

    python3 -I scripts/check-sliced-plates.py
    python3 -I scripts/check-sliced-plates.py path/to/plate.gcode.3mf ...

A sliced plate (`*.gcode.3mf` under hardware/) carries its own copy of each
part's mesh, named after the STL it was sliced from (`3D/Objects/<name>.stl_N.model`).
PRINTING.md says to print the committed plate without re-slicing, so a plate
whose embedded mesh no longer matches the committed STL of that name prints an
old part. Each embedded object must match a committed STL with the same file
name in volume and surface area (both unchanged by the slicer's placement and
rotation). The triangle count is not compared: the slicer may repair a mesh.

Fix a failure by re-slicing the plate from the current STLs
(hardware/rook/print/slice*.sh) and committing it, or by deleting the plate
and the docs rows that point at it.
"""

import glob
import math
import os
import re
import struct
import sys
import xml.etree.ElementTree as ET
import zipfile

REL_TOL = 5e-4  # 0.05 %: float32 STL vs the slicer's decimal vertices
NS = "{http://schemas.microsoft.com/3dmanufacturing/core/2015/02}"
OBJECT = re.compile(r"^3D/Objects/(?P<stl>.+\.stl)_\d+\.model$")


def measure(triangles):
    """Return (|volume| mm^3, area mm^2) of a triangle list."""
    vol6 = area2 = 0.0
    for a, b, c in triangles:
        vol6 += (a[0] * (b[1] * c[2] - b[2] * c[1])
                 + a[1] * (b[2] * c[0] - b[0] * c[2])
                 + a[2] * (b[0] * c[1] - b[1] * c[0]))
        u = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
        w = (c[0] - a[0], c[1] - a[1], c[2] - a[2])
        area2 += math.sqrt((u[1] * w[2] - u[2] * w[1]) ** 2
                           + (u[2] * w[0] - u[0] * w[2]) ** 2
                           + (u[0] * w[1] - u[1] * w[0]) ** 2)
    return abs(vol6) / 6.0, area2 / 2.0


def stl_triangles(path):
    with open(path, "rb") as f:
        data = f.read()
    n = struct.unpack_from("<I", data, 80)[0]
    unpack = struct.Struct("<12f").unpack_from
    tris = []
    for i in range(n):
        v = unpack(data, 84 + 50 * i)
        tris.append((v[3:6], v[6:9], v[9:12]))
    return tris


def model_triangles(xml_bytes):
    tris = []
    for mesh in ET.fromstring(xml_bytes).iter(NS + "mesh"):
        verts = [(float(v.get("x")), float(v.get("y")), float(v.get("z")))
                 for v in mesh.iter(NS + "vertex")]
        tris += [(verts[int(t.get("v1"))], verts[int(t.get("v2"))], verts[int(t.get("v3"))])
                 for t in mesh.iter(NS + "triangle")]
    return tris


def close(a, b):
    return abs(a - b) <= REL_TOL * max(abs(a), abs(b))


def main(argv):
    root = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    os.chdir(root)
    plates = argv or sorted(glob.glob("hardware/**/*.gcode.3mf", recursive=True))
    stls = {}
    for path in sorted(glob.glob("hardware/**/*.stl", recursive=True)):
        stls.setdefault(os.path.basename(path), []).append(path)

    measured = {}
    failures = 0
    for plate in plates:
        with zipfile.ZipFile(plate) as z:
            objects = sorted(n for n in z.namelist() if OBJECT.match(n))
            seen = set()
            if not objects:
                print(f"FAIL {plate}: no 3D/Objects/<name>.stl_N.model inside; "
                      "re-slice it from the committed STLs.")
                failures += 1
            for name in objects:
                stl = OBJECT.match(name).group("stl")
                vol, area = measure(model_triangles(z.read(name)))
                if (stl, round(vol, 1), round(area, 1)) in seen:
                    continue
                seen.add((stl, round(vol, 1), round(area, 1)))
                candidates = stls.get(stl, [])
                for path in candidates:
                    if path not in measured:
                        measured[path] = measure(stl_triangles(path))
                if any(close(vol, measured[p][0]) and close(area, measured[p][1])
                       for p in candidates):
                    continue
                failures += 1
                if candidates:
                    now = "; ".join(f"{p} {measured[p][0]:.1f} mm^3 / {measured[p][1]:.1f} mm^2"
                                    for p in candidates)
                    print(f"FAIL {plate}: {stl} was sliced at {vol:.1f} mm^3 / {area:.1f} mm^2, "
                          f"committed {now}. The plate prints an old part: re-slice it from "
                          f"the current STLs (hardware/rook/print/slice*.sh) or delete it and "
                          f"the docs rows that point at it.")
                else:
                    print(f"FAIL {plate}: {stl} has no committed STL of that name under "
                          f"hardware/. Re-slice the plate from committed STLs or delete it.")
    print(f"{len(plates)} sliced plate(s), {failures} stale object(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
