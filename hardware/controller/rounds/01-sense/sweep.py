"""Screen routes using generated KiCad traces and the frozen pad polygons."""

import csv
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import copper
from variants import control, candidate, OPTIONS, SENSE


def point(x, y):
    return [round(float(x) - 100, 6), round(100 - float(y), 6)]


def geometry(board):
    # Only the pinned control and this generator's copper syntax are supported.
    tracks, vias = [], []
    for item in re.findall(
        r'(?ms)^\t\((?:segment|via)\b.*?\(uuid "[^"]+"\)\s*\)', board
    ):
        if not (net := re.search(r'\(net "(VBAT|VBAT_SENSE_HI)"\)', item)):
            continue

        def fields(key):
            return re.search(r"\(" + key + r" ([^)]+)\)", item)[1]

        if item.startswith("\t(segment"):
            layer = ['"F.Cu"', '"In1.Cu"', '"In2.Cu"', '"B.Cu"'].index(fields("layer"))
            tracks.append(
                [
                    net[1],
                    layer,
                    point(*fields("start").split()),
                    point(*fields("end").split()),
                    float(fields("width")),
                ]
            )
        else:
            vias.append(
                [
                    net[1],
                    point(*fields("at").split()),
                    float(fields("size")),
                    float(fields("drill")),
                ]
            )
    return dict(
        pads=json.loads((HERE / "pads.json").read_text()), tracks=tracks, vias=vias
    )


def simulate():
    board = control()
    base = geometry(board)
    for mesh, fine, plating, low_bias, high_bias in [
        ("coarse", False, 0.020, 0, 0),
        ("fine", True, 0.020, 0, 0),
        ("thin", True, 0.015, 0, 0),
        ("south-south", True, 0.020, -0.5, -0.5),
        ("north-north", True, 0.020, 0.5, 0.5),
        ("south-north", True, 0.020, -0.5, 0.5),
        ("north-south", True, 0.020, 0.5, -0.5),
    ]:
        low = copper.sheet(base, "VBAT", fine, plating, low_bias)(
            "Q1000.2", "R701.1", "U7.7", "R701.1"
        )
        for name in ["control", *OPTIONS]:
            model = base if name == "control" else geometry(candidate(board, name))
            high = copper.sheet(model, SENSE, fine, plating, high_bias)
            drop = high("R701.2", "U4.2")
            error = high("R701.2", "U4.2", "R701.2", "U7.10") + low
            if name == "control":
                reference = drop
                if mesh == "fine" and abs(error - 11.960841) > 0.001:
                    raise ValueError("Control disagrees with routed-power extraction")
            state = (
                "control"
                if name == "control"
                else (
                    "reject"
                    if abs(error) >= 0.1 or drop > reference + 0.1
                    else "review"
                )
            )
            yield [
                name,
                mesh,
                *OPTIONS.get(name, ("", "", "")),
                f"{drop:.6f}",
                f"{error:.6f}",
                f"{300 * (1 + error / 10):.3f}",
                state,
            ]


if __name__ == "__main__":
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(
        "variant case tap_um via_x_um width_um force_mohm error_mohm indicated_mA_at_300mA screen".split()
    )
    writer.writerows(simulate())
