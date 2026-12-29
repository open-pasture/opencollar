"""Shared solid helpers for Pannier 14B. Millimetres. No design numbers live here."""
import manifold3d as m
import numpy as np
import trimesh as tm

M, CS = m.Manifold, m.CrossSection
CLEAR_D, HEAD_D = 3.4, 6.6        # M3 shank and low-profile button head


def box(x, y, z, l, w, h):
    """Centred on x, y. Rises from z."""
    return M.cube((l, w, h)).translate((x - l / 2, y - w / 2, z))


def pin(x, y, z, d, h):
    return M.cylinder(h, d / 2, quality=48).translate((x, y, z))


def rr(l, w, r):
    return CS.square((l - 2 * r, w - 2 * r), True).offset(r, quality=64)


def dot(x, y, r):
    return CS.circle(r, 48).translate((x, y))


def add(items):
    items = list(items)
    return (CS if isinstance(items[0], CS) else M).batch_boolean(items, m.OpType.Add)


def ex(cs, z, h):
    return cs.extrude(h).translate((0, 0, z))


def grow(cs, d):
    return cs.offset(d, quality=48)


def steps(z0, z1, dz=0.4):
    edges = np.linspace(z0, z1, max(1, round((z1 - z0) / dz)) + 1)
    return list(zip(edges, edges[1:]))


def chamfer(cs, z0, z1, c):
    """Extrude cs with a stepped 45 degree chamfer c on the z0 edge."""
    return add([ex(grow(cs, -(z0 + c - a)), a, b - a) for a, b in steps(z0, z0 + c)] + [ex(cs, z0 + c, z1 - z0 - c)])


RIB, RIB_GAP, RIB_SIDE = 0.45, 0.2, 0.4      # one line wide; one layer under the face it holds; off the walls


def ribs(space, pitch):
    """Break-out grid that holds up the ceiling of a space open at the print bed, Z = 0. space starts below Z = 0.
    It stops one layer short of the ceiling and hangs on the part only by a 0.4 high tab at the ends of its Y ribs."""
    x0, y0, _, x1, y1, z1 = space.bounding_box()

    def lines(a, b):
        n = max(1, round((b - a) / pitch) - 1)
        return np.linspace(a, b, n + 2)[1:-1]
    along_y = add(box(x, (y0 + y1) / 2, 0, RIB, y1 - y0 + 1, z1) for x in lines(x0, x1))
    grid = along_y + add(box((x0 + x1) / 2, y, 0, x1 - x0, RIB, z1) for y in lines(y0, y1))
    for dx, dy in ((RIB_SIDE, 0), (-RIB_SIDE, 0), (0, RIB_SIDE), (0, -RIB_SIDE)):
        grid ^= space.translate((dx, dy, -RIB_GAP))
    return grid + (along_y ^ box((x0 + x1) / 2, (y0 + y1) / 2, 0, 400, 400, 0.4))


def logo(size):
    rows = ["11100", "10100", "11100", "00011", "00011"]
    return add(CS.square((size * 0.171,) * 2, True).translate(((j - 2) * size / 5, (2 - i) * size / 5))
               for i, row in enumerate(rows) for j, v in enumerate(row) if v == "1")


def screw(x, y, head_z, length, d=3.0):
    """Button-head screw. head_z is the bearing face; the shank runs along +Z or -Z."""
    s = 1 if length > 0 else -1
    return pin(x, y, min(head_z, head_z + length), d, abs(length)) + pin(x, y, head_z - 1.65 if s > 0 else head_z, 5.7, 1.65)


def lift(s, h, n=24):
    """Volume a part sweeps when it is pulled straight out along Z by h."""
    return add(s.translate((0, 0, h * i / n)) for i in range(n + 1))


def mesh(s):
    a = s.to_mesh()
    return tm.Trimesh(a.vert_properties[:, :3], a.tri_verts)


def bed(s, flip=False):
    """Mesh on its print face, centred, edges too short for STL merged. flip may be a function that stands the part up."""
    s, flip = (flip(s), False) if callable(flip) else (s, flip)
    a = mesh(s.simplify(0.008).rotate((180, 0, 0)) if flip else s.simplify(0.008))
    a.apply_translation(-a.bounds.mean(axis=0) * [1, 1, 0] - [0, 0, a.bounds[0, 2]])
    return a
