"""Run deterministic offline checks from any directory."""
import csv
import re
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree

root = Path(__file__).resolve().parent
for doc in root.glob("*.md"):
    for link in re.findall(r"\]\(([^)]+)\)", doc.read_text()):
        assert (root / link).is_file(), link
ElementTree.parse(root / "fit.svg")
for table in root.glob("*.csv"):
    rows = list(csv.reader(table.read_text().splitlines()))
    assert all(len(row) == len(rows[0]) for row in rows)
    if table.name == "units.csv":
        assert [r[0] for r in rows[1:]] == [f"R1-{n:03}" for n in range(1, 21)]


def check(raw, result=None):
    source = temp / "input.txt"
    output = temp / "out.csv"
    source.write_text(raw)
    cmd = [sys.executable, "-I", root / "export.py", "SYNTHETIC", "demo", source, output]
    run = subprocess.run(cmd, capture_output=True, text=True)
    if result is None:
        assert run.returncode == 2 and not output.exists(), run
        return
    assert run.returncode == 0 and result in run.stdout, run
    data = output.read_bytes()
    output.unlink()
    return data


with TemporaryDirectory() as folder:
    temp = Path(folder)
    sample = (root / "synthetic.txt").read_text()
    assert check(sample, "1 missing seconds") == (root / "sample.csv").read_bytes()
    check(sample + sample)
    check(sample.replace("02Z", "00Z"))
    check(sample.replace("(no boundary)", "v1 state=inside"))
    check(sample.replace("00:00:00Z", "00:00:60Z"))
    check(sample.replace("0.000001", "91.000001"))
    check(sample.replace("acc=", "bad="))
    check("Buzzer ready\n" + sample)
    check("")
    start = datetime(2026, 1, 1)
    lines = [sample.splitlines(True)[1].replace(
        "2026-01-01T00:00:00Z", (start + timedelta(seconds=i)).strftime("%Y-%m-%dT%H:%M:%SZ")
    ) for i in range(300)]
    check("".join(lines), "window PASS")
    check("".join(lines[:-1]), "window HOLD")
    check("".join(lines[:10] + lines[15:]), "window HOLD")
    check("".join(lines).replace("5.9m", "10.1m"), "window HOLD")
print("Local links, SVG, CSV tables, sample, rejection and window checks passed")
