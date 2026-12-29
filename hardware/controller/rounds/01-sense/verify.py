"""Offline integrity checks for the frozen sense experiment, without KiCad or SciPy."""

from collections import Counter
import csv
import hashlib
import math
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from variants import BASE, OPTIONS, candidate, control

CASES = {
    "coarse",
    "fine",
    "thin",
    "north-north",
    "north-south",
    "south-north",
    "south-south",
}
FINALISTS = {
    "K09": "04347b72844aa129bf9d9ca83dc8959fb81eb8040be736b716298954b342910f",
    "K10": "8ba5a23ec1327d0e45661edab0610dcbd23400977472e47b750aa0beb68ffc15",
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def verify():
    board = control()
    for name, digest in FINALISTS.items():
        data = candidate(board, name).encode()
        require(
            hashlib.sha256(data).hexdigest() == digest,
            f"Unreviewed board change in {name}",
        )
    with (BASE / "parts.csv").open() as f:
        parts = list(csv.DictReader(f))
    refs = re.findall(r'\(property "Reference" "([^"]+)"', board)
    require(
        len(parts) == 224
        and Counter(r["ref"] for r in parts)
        == Counter(r for r in refs if not r.startswith("H")),
        "Parts list differs from PCB",
    )
    models = re.findall(r'\(model "([^"]+)"', board)
    require(len(models) == 179, "Model count changed")
    for m in models:
        if not m.startswith("${KICAD10_3DMODEL_DIR}/"):
            require(
                m.startswith("${KIPRJMOD}/models/")
                and (BASE / m.split("/", 1)[1]).is_file(),
                f"Missing local model {m}",
            )
    with (HERE / "results.csv").open() as f:
        rows = list(csv.DictReader(f))
    cases = {(r["variant"], r["case"]): r for r in rows}
    expected = {(name, case) for name in ["control", *OPTIONS] for case in CASES}
    require(
        set(cases) == expected and len(rows) == len(expected),
        "Missing, duplicate or unexpected cases",
    )
    rejected = set()
    for (name, case), row in cases.items():
        dims = tuple(row[k] for k in ("tap_um", "via_x_um", "width_um"))
        require(
            dims == tuple(map(str, OPTIONS.get(name, ("", "", "")))),
            f"{name} geometry mismatch",
        )
        error = float(row["error_mohm"])
        force = float(row["force_mohm"])
        reference = float(cases["control", case]["force_mohm"])
        current = float(row["indicated_mA_at_300mA"])
        require(
            math.isfinite(force)
            and force > 0
            and abs(current - 300 * (1 + error / 10)) < 0.00052,
            f"{name} {case} invalid units",
        )
        expected_state = "control"
        if name != "control":
            expected_state = "review"
            if abs(error) >= 0.1 or force > reference + 0.1:
                expected_state = "reject"
                rejected.add(name)
        require(row["screen"] == expected_state, f"{name} {case} decision mismatch")
    require(
        rejected == {f"K{i:02}" for i in range(13, 25)},
        "Round decision changed. Inspect every failure.",
    )
    for line in (HERE / "SHA256SUMS").read_text().splitlines():
        digest, relative = line.split("  ", 1)
        path = BASE.parent / relative
        require(
            path.resolve().is_relative_to(BASE.parent)
            and path.is_file()
            and not path.is_symlink()
            and hashlib.sha256(path.read_bytes()).hexdigest() == digest,
            f"Frozen input or evidence changed: {relative}",
        )
    print(
        f"Rev A, {len(OPTIONS)} routes, {len(rows)} records, {len(rejected)} rejected. Order remains on hold."
    )


if __name__ == "__main__":
    verify()
