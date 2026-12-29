"""Generate isolated KiCad copies for the Rev A sense experiment (board-local mm)."""

import argparse
import hashlib
import itertools
from pathlib import Path
import re
import shutil
import uuid

BASE = Path(__file__).resolve().parents[2] / "rev-a"
DIGEST = "58b171487e69f32f0268c6030a01e472b560a4020493a7713485fafb9333042e"
SENSE = "VBAT_SENSE_HI"
NTC = "NTC_WINDOW"
# Tap heights, via x positions and trace widths in micrometres.
OPTIONS = {
    f"K{i:02}": dims
    for i, dims in enumerate(
        itertools.product(
            (10100, 10250, 10400, 10550), (53750, 53800, 53850), (100, 150)
        ),
        1,
    )
}


def control():
    data = (BASE / "controller.kicad_pcb").read_bytes()
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise ValueError("Rev A changed. Freeze a new control before editing routes.")
    return data.decode()


def traces(name):
    tap, x, width = (um / 1000 for um in OPTIONS[name])
    # End the high-current route at the existing T junction, before the gauge via.
    yield SENSE, "B.Cu", 0.15, [(53.675, 14.025), (51.575, 16.125)]
    # Move the thermistor branch below the new sense via. Both endpoints stay put.
    yield (
        NTC,
        "B.Cu",
        0.10,
        [(54.325, 10.575), (54.2, 10.45), (53.3, 10.45), (52.925, 10.825)],
    )
    yield SENSE, "F.Cu", width, [(53.375, tap), (x, tap + x - 53.375), (x, 11)]
    yield SENSE, "B.Cu", width, [(x, 11), (54.175, 11 + 54.175 - x), (54.175, 13.525)]


def xy(point):
    x, y = point
    return f"{100 + x:.6f} {100 - y:.6f}"


def candidate(board, name):
    remove = {
        (SENSE, "154.175 86.475"),
        (NTC, "154.325 89.425"),
        (NTC, "153.775 88.875"),
        (NTC, "153.625 88.875"),
        (NTC, "153.325 89.175"),
    }

    def keep(match):
        segment = match[0]
        key = (
            re.search(r'\(net "([^"]+)"', segment)[1],
            re.search(r"\(start ([^)]+)", segment)[1],
        )
        if key in remove and '(layer "B.Cu")' in segment:
            remove.remove(key)
            return ""
        return segment

    board = re.sub(r"(?ms)^\t\(segment\n.*?^\t\)\n", keep, board)
    if remove:
        raise ValueError(f"Missing source traces {remove}")
    additions = []
    for net, layer, width, points in traces(name):
        for a, b in itertools.pairwise(points):
            additions.append(
                f"(segment (start {xy(a)}) (end {xy(b)}) (width {width}) "
                f'(layer "{layer}") (net "{net}")'
            )
    via = xy((OPTIONS[name][1] / 1000, 11))
    additions.append(
        f'(via (at {via}) (size 0.45) (drill 0.2) (layers "F.Cu" "B.Cu") (net "{SENSE}")'
    )
    blocks = []
    for text in additions:
        uid = uuid.uuid5(uuid.NAMESPACE_URL, "opencollar/rev-a/sense/" + text)
        blocks.append(f'\t{text} (uuid "{uid}"))\n')
    pos = board.index("\n\t(segment\n") + 1
    return board[:pos] + "".join(blocks) + board[pos:]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", choices=OPTIONS)
    parser.add_argument(
        "destination", type=Path, help="new directory, never an existing checkout"
    )
    args = parser.parse_args()
    pcb = candidate(control(), args.name)
    shutil.copytree(BASE, args.destination)
    (args.destination / "controller.kicad_pcb").write_text(pcb)
    print(f"{args.name} created. Refill zones and run DRC before review.")
