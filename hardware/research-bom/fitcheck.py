"""A second fit check of one R1 collar, by a different method from platform/cad/verify.py: a 0.5 mm grid, not solid overlaps.

    python -B fitcheck.py <research-r1 folder> [<collar.py>]

1. Every grid cell inside a pod may belong to one thing only.   2. The gap round each real part.
3. How much bigger each guessed part may turn out.               4. Where a box of a given size still fits.
"""
from itertools import permutations
from pathlib import Path
import sys

import numpy as np

root = Path(sys.argv[1]).resolve()
sys.argv = [sys.argv[0], *sys.argv[2:]]
sys.path.insert(0, str(root / "platform/cad"))
import loadout
import pods

H, X0, Y0, NX, NY = .5, -56.0, -70.0, 200, 290
Z = np.arange(.25, 34, H)


def cells(s):
    """Grid cells whose middle is inside solid s."""
    out = np.zeros((len(Z), NX, NY), bool)
    if s.is_empty():
        return out
    b = s.bounding_box()
    for k, z in enumerate(Z):
        if b[2] <= z <= b[5]:
            turn = np.zeros((NX, NY + 1), int)                      # each edge flips the cells past where it crosses a row
            for poly in s.slice(float(z)).to_polygons():
                for (x1, y1), (x2, y2) in zip(poly, np.roll(poly, -1, 0)):
                    i = np.arange(max(0, int(np.ceil((min(x1, x2) - X0) / H - .5))), min(NX, int(np.ceil((max(x1, x2) - X0) / H - .5))))
                    if len(i):
                        y = y1 + (X0 + (i + .5) * H - x1) * (y2 - y1) / (x2 - x1)
                        np.add.at(turn, (i, np.clip(np.ceil((y - Y0) / H - .5), 0, NY).astype(int)), 1 if x2 > x1 else -1)
            out[k] = turn.cumsum(1)[:, :NY] != 0
    return out


def places(free, size):
    """Lowest corners where a box of size fits, any of six ways round. size in mm, rounded up to the grid."""
    c = np.pad(free.astype(np.int32), ((1, 0),) * 3).cumsum(0).cumsum(1).cumsum(2)
    got = []
    for way in sorted(set(permutations(size))):
        n = [int(np.ceil(v / H - 1e-6)) for v in (way[2], way[0], way[1])]
        if any(a > b for a, b in zip(n, free.shape)):
            continue
        t = lambda i, j, k: c[(slice(n[0], None) if i else slice(None, -n[0])), (slice(n[1], None) if j else slice(None, -n[1])), (slice(n[2], None) if k else slice(None, -n[2]))]
        full = t(1, 1, 1) - t(0, 1, 1) - t(1, 0, 1) - t(1, 1, 0) + t(0, 0, 1) + t(0, 1, 0) + t(1, 0, 0) - t(0, 0, 0)
        for k, i, j in np.argwhere(full == np.prod(n)):
            got.append((way, (X0 + i * H + way[0] / 2, Y0 + j * H + way[1] / 2, float(Z[k] - H / 2))))
    return got


def pod(p):
    rows = pods.table(p)
    base, lid = (pods.PARTS[p.title() + k][0] for k in ("Base", "Shell"))
    solid = {**{r.name: r.solid() for r in rows}, "base": base, "lid": lid, "O-ring": pods.oring(p), "boot": pods.SHELLS[p]["Boot" + p.title()]}
    grid = {k: cells(s) for k, s in solid.items()}
    count = sum(g.astype(np.uint8) for k, g in grid.items() if k not in ("boot", "O-ring"))      # those two are squeezed on purpose
    clash = []
    if (count > 1).any():
        names = [k for k in grid if k not in ("boot", "O-ring")]
        clash = [(a, b, int((grid[a] & grid[b]).sum())) for i, a in enumerate(names) for b in names[i + 1:] if (grid[a] & grid[b]).any()]
    return rows, solid, grid, clash


def inside(p, grid):
    """Free cells of the closed pod."""
    used = np.any(list(grid.values()), 0)
    room = np.zeros_like(used)
    wall = cells(pods.ex(pods.opening[p], pods.FLOOR, pods.ROOF_Z[p] - pods.FLOOR))
    room |= wall
    return room & ~used


if __name__ == "__main__":
    print("====", loadout.NAME)
    for p in pods.PODS:
        rows, solid, grid, clash = pod(p)
        print(f"{p}: {len(rows)} things, cells claimed twice:", clash or "none")
        for r in rows:
            if r.kind == "part":
                near = sorted((round(solid[r.name].min_gap(s, 20), 2), k) for k, s in solid.items() if k != r.name)
                print(f"   {r.label:8s} {r.name:16s} " + ", ".join(f"{k} {v}" for v, k in near if v < .5))
