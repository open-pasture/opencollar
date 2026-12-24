"""Write ../images/compare.jpg: Pannier 12A on the left, 13A on the right, same neck and scale.

    python -B compare_image.py        needs ../../pannier12 beside this folder, and what render.py needs
"""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OURS = ("render", "assembly", "balance", "pods", "strapkit", "shape", "spec")


def load(cad):
    """The design's own modules: both folders use the same names."""
    for k in OURS:
        sys.modules.pop(k, None)
    sys.path.insert(0, str(cad))
    import render, assembly, balance
    sys.path.pop(0)
    parts = assembly.collar(1070, bought=False) + [(k, s) for k, s in assembly.collar(1070) if k == "steel"]
    return render, parts + [("neck", assembly.neck_solid(balance.Neck(1070), 150))]


old_render, old = load(HERE.parents[1] / "pannier12" / "cad")
render, new = load(HERE)
render.COLOR.update({k: v for k, v in old_render.COLOR.items() if k not in render.COLOR})
render.shot("compare.jpg", [(k, s.translate((-230, 0, 0))) for k, s in old] + [(k, s.translate((230, 0, 0))) for k, s in new],
            (0, -1, .35), size=(1700, 1100), zoom=1.45)
