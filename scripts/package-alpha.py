"""Check the opencollar (alpha) bench kit and optionally write a reproducible ZIP."""
import argparse
import csv
import hashlib
import io
from pathlib import Path
import re
import zipfile

ROOT = Path(__file__).resolve().parents[1]
KIT = ROOT / "hardware/alpha"
PARTS = "Body Plate A B C Cassette".split()
GAUGES = "FirstFit Web Warp Nose Mate Panel Board Buckle Patch".split()
IMAGES = "family collar test clamp web stack ballast start seat empty lid rf".split()


def collect():
    files = {}
    names = [
        "README.md", "BUILD.md", "BOM.csv", "CAD.md", "REPORT.md", "Electronics-fit.pdf",
        "cad/requirements.txt", "cad/files.sha256", "cad/dimple.py", "cad/foundation.py",
        "cad/verify.py", "cad/inputs/base.stl", "cad/inputs/cap.stl", "cad/inputs/word.json",
        "tools/coupons.py",
        *(f"stl/{p}.stl" for p in PARTS),
        *(f"coupons/{p}.stl" for p in GAUGES),
        *(f"images/{p}.jpg" for p in IMAGES),
    ]
    licenses = ["NOTICE", "LICENSE", "LICENSES/CC-BY-4.0.txt", "LICENSES/CERN-OHL-W-2.0.txt"]
    for name in names + licenses:
        path = (ROOT if name in licenses else KIT) / name
        if path.resolve() != path or not path.is_file() or not path.stat().st_size:
            raise ValueError(f"Missing, empty or linked file: {name}")
        files[name] = path.read_bytes()
    return files


def verify(files):
    expected = {n for n in files if n.startswith(("stl/", "coupons/"))}
    for line in files["cad/files.sha256"].decode().splitlines():
        digest, name = line.split()
        expected.remove(name)
        if hashlib.sha256(files[name]).hexdigest() != digest:
            raise ValueError(f"Changed mesh: {name}")
    if expected:
        raise ValueError(f"Missing checksums: {expected}")
    for name, data in files.items():
        if name.endswith(".md"):
            for link in re.findall(r'\]\(([^)]+)\)', data.decode()):
                target = link.split("#")[0]
                if target and not target.startswith("https://") and target not in files:
                    if not any(p.startswith(target.rstrip("/") + "/") for p in files):
                        raise ValueError(f"{name}: missing {target}")
    rows = list(csv.reader(io.StringIO(files["BOM.csv"].decode())))
    if len(rows) < 2 or any(len(r) != 6 for r in rows):
        raise ValueError("Expected a six-column parts list")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", nargs="?", type=Path)
    args = parser.parse_args()
    files = collect()
    verify(files)
    if args.output:
        with zipfile.ZipFile(args.output, "w") as archive:
            for name, data in sorted(files.items()):
                entry = zipfile.ZipInfo("opencollar-alpha-09D/" + name)
                entry.external_attr = 0o100644 << 16
                archive.writestr(entry, data, compress_type=zipfile.ZIP_DEFLATED)
        with zipfile.ZipFile(args.output) as archive:
            if archive.testzip() or any(archive.read("opencollar-alpha-09D/" + k) != v for k, v in files.items()):
                raise ValueError("Archive readback failed")
    print(f"opencollar (alpha): checked {len(files)} files including 15 printable meshes")


if __name__ == "__main__":
    main()
