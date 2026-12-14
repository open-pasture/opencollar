"""Convert a saved R1 log to CSV. No serial access or host timestamps."""
import argparse
import csv
import re
from datetime import datetime
from pathlib import Path

FIX = re.compile(
    r"\bfix (-?\d+\.\d{6}),(-?\d+\.\d{6}) acc=(\d+\.\d)m sats=(\d+) "
    r"\(no boundary\) at=(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ)"
)
HEADER = "unit_id,run_id,line,utc,lat_deg,lon_deg,acc_m,sats_used,gap_s".split(",")


def convert(lines, unit, run):
    rows = []
    last = None
    for number, raw in enumerate(lines, 1):
        line = re.sub(r"\x1b\[[0-9;]*m", "", raw).strip()
        if any(token in line for token in ("Bench boundary", "enforced from flash",
                                           "staged boundar", "cue=", ", herd ", "Buzzer ready")):
            raise ValueError(f"unexpected state at line {number}")
        if not re.search(r"\bfix(?:\s|$)", line) or re.search(r"tracked, \d+ in fix$", line):
            continue
        match = FIX.search(line)
        if not match or match.end() != len(line):
            raise ValueError(f"unexpected fix at line {number}")
        lat, lon, acc, sats, utc = match.groups()
        stamp = datetime.strptime(utc, "%Y-%m-%dT%H:%M:%SZ")
        gap = int((stamp - last).total_seconds()) if last else None
        if (abs(float(lat)) > 90 or abs(float(lon)) > 180 or int(sats) < 1
                or (gap is not None and gap <= 0)):
            raise ValueError(f"invalid fix at line {number}")
        rows.append((unit, run, number, utc, lat, lon, acc, sats, gap))
        last = stamp
    if not rows:
        raise ValueError("no fixes")
    return rows


def screen(rows):
    """Evaluate only the first five minutes of fixes. Boot and fit need review."""
    elapsed = 0
    count = good = longest = 0
    for row in rows:
        gap = row[-1] or 0
        longest = max(longest, gap)
        elapsed += gap
        if elapsed >= 300:
            break
        count += 1
        good += int(row[-2]) >= 4 and float(row[-3]) <= 10
        if elapsed == 299:
            break
    passed = elapsed >= 299 and count >= 285 and longest <= 5 and good * 10 >= count * 9
    return f"window {'PASS' if passed else 'HOLD'}: {count}/300 fixes, {good} good, max gap {longest}s"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("unit", choices=["SYNTHETIC"] + [f"R1-{i:03}" for i in range(1, 21)])
    parser.add_argument("run")
    parser.add_argument("log", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}", args.run):
        parser.error("use a short alphanumeric run ID with optional hyphens or underscores")
    try:
        rows = convert(args.log.read_text(encoding="utf-8").splitlines(), args.unit, args.run)
        with args.output.open("x", newline="", encoding="utf-8") as output:
            writer = csv.writer(output, lineterminator="\n")
            writer.writerow(HEADER)
            writer.writerows(rows)
    except (ValueError, OSError) as error:
        parser.error(str(error))
    print(f"{len(rows)} fixes, {sum((r[-1] or 1) - 1 for r in rows)} missing seconds")
    print(screen(rows))
