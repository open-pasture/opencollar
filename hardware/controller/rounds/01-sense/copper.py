"""Linear triangular copper sheet solve. x,y,z in mm. Conductance in 1/mΩ."""

import numpy as np, shapely as s, math, triangle
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import splu
from scipy.sparse.csgraph import connected_components

t = [0.035, 0.0152, 0.0152, 0.035]
z = [0, 0.1245, 1.4047, 1.5292]
rho = 0.01724


def poly(parts):
    return s.union_all([s.Polygon(p[0], p[1:]).buffer(0) for p in parts])


def layer(data, net, l):
    ps = []  # Neither sense net has zones.
    pads = {}
    for n, k, name, c, p in data["pads"]:
        if n == net and l == k:
            if name in pads:
                name += "b"
            pads[name] = (c, poly(p))
            ps.append(pads[name][1])
    for n, k, a, b, w in data["tracks"]:
        if n == net and k == l:
            ps.append(s.LineString([a, b]).buffer(w / 2, quad_segs=8))
    holes = []
    vias = []
    for n, c, d, h in data["vias"]:
        if n == net:
            vias.append((c, h))
            ps.append(s.Point(c).buffer(d / 2, quad_segs=8))
            holes.append(s.Point(c).buffer(h / 2, quad_segs=5))
    g = s.union_all(ps, grid_size=0.0001).difference(s.union_all(holes))
    return g, pads, vias


def mesh(g, extras, area):
    # Triangle receives constrained segments. Remove triangles in all holes by centroid.
    rings = s.get_rings(s.get_parts(g))
    v = []
    ed = []
    for ring in rings:
        coords = list(ring.coords)[:-1]
        j = len(v)
        if len(coords) < 3:
            continue
        ed.extend((j + i, j + (i + 1) % len(coords)) for i in range(len(coords)))
        v.extend(coords)
    v.extend(extras)
    v, idx = np.unique(np.array(v), axis=0, return_inverse=True)
    ed = idx[np.array(ed)]
    obj = triangle.triangulate(dict(vertices=v, segments=ed), "pq23a%.6fQ" % area)
    V = obj["vertices"]
    T = obj["triangles"]
    m = V[T].mean(axis=1)
    s.prepare(g)
    T = T[s.contains_xy(g, m[:, 0], m[:, 1])]
    use, remap = np.unique(T, return_inverse=True)
    return V[use], remap.reshape(-1, 3)


def stiffness(V, T, thickness):
    q = V[T]
    diff = q[:, [1, 2, 0]] - q[:, [2, 0, 1]]
    double = np.abs(diff[:, 0, 0] * diff[:, 1, 1] - diff[:, 0, 1] * diff[:, 1, 0])
    assert np.all(double > 0)
    return (diff @ diff.transpose(0, 2, 1)) * (thickness / rho / (2 * double))[
        :, None, None
    ]


def sheet(data, net, fine=False, plating=0.020, bias=0):
    terminals = {}
    start = 0
    prev = None
    entries = []
    for l, h in enumerate(t):
        g, pads, vias = layer(data, net, l)
        if g.is_empty:
            continue
        extra = []
        for name, (c, pad) in pads.items():
            # Integrate drive/sense uniformly over central half width and length of contact.
            box = pad.bounds
            x, y = c
            for a in [-0.22, 0, 0.22]:
                for b in [-0.22, 0, 0.22]:
                    pt = (x + a * (box[2] - box[0]), y + b * (box[3] - box[1]))
                    if pad.contains(s.Point(pt)) and g.contains(s.Point(pt)):
                        extra.append(pt)
        V, T = mesh(g, extra, 0.011 / (4 if fine else 1))
        K = stiffness(V, T, h)
        remap = np.arange(len(V))
        tree = cKDTree(V)
        for c, d in vias:
            ids = np.array(tree.query_ball_point(c, d * 0.50001))
            assert len(ids) >= 20, (net, l, c, d, len(ids))
            remap[ids] = ids[0]
        u, renum = np.unique(remap, return_inverse=True)
        renum += start
        start += len(u)
        if vias:
            viaids = np.array(
                [renum[tree.query_ball_point(c, d * 0.50001)[0]] for c, d in vias]
            )
            if prev is not None:
                for a, b, (_, d) in zip(prev, viaids, vias):
                    conduct = math.pi * d * plating / ((z[l] - z[l - 1]) * rho)
                    entries.append(
                        (
                            [a, b, a, b],
                            [a, b, b, a],
                            [conduct, conduct, -conduct, -conduct],
                        )
                    )
            prev = viaids
        array = renum[T]
        entries.append(
            (
                np.repeat(array, 3, axis=1).ravel(),
                np.tile(array, (1, 3)).ravel(),
                K.ravel(),
            )
        )
        for name, (c, pad) in pads.items():
            ids = [i for i, pt in enumerate(extra) if pad.contains(s.Point(pt))]
            assert ids, name
            terminals[name] = renum[tree.query(np.array(extra)[ids])[1]]
    A, B, C = map(np.concatenate, zip(*entries))
    K = coo_matrix((C, (A, B)), shape=(start, start)).tocsc()
    count, components = connected_components(K, directed=False)
    groups = {components[x[0]] for x in terminals.values()}
    assert len(groups) == 1, (net, groups)
    ground = np.unique(components, return_index=True)[1]
    K = K + coo_matrix((np.ones(count), (ground, ground)), shape=K.shape).tocsc()
    factor = splu(K, permc_spec="MMD_AT_PLUS_A", diag_pivot_thresh=0)

    def contacts(names):
        # Same current fraction per named pad, then per point in that pad.
        b = np.zeros(start)
        for name in names.split("+"):
            ids = terminals[name]
            weights = np.full(len(ids), 1 / len(ids))
            if bias and name in {"R701.1", "R701.2"}:
                # Every x column has the same south, centre and north weights.
                if len(ids) != 9:
                    raise ValueError("Expected the 3 x 3 shunt contact grid")
                weights *= np.tile([1 - bias, 1, 1 + bias], 3)
            np.add.at(b, ids, weights / len(names.split("+")))
        return b

    def test(a, b, c=None, d=None):
        src = contacts(a) - contacts(b)
        v = factor.solve(src)
        assert np.max(np.abs(K @ v - src)) < 1e-7
        return float((contacts(c or a) - contacts(d or b)) @ v)

    return test
