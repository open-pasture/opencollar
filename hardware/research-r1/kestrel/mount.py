"""Is the IMU held rigidly? Lowest natural frequencies of the IMU board on its real load path. An estimate: nothing here was tapped or measured.

    cd platform && ~/pannier-venv/bin/python -B ../kestrel/mount.py

Path: IMU board - two M2 standoffs and nine socket pins - carrier board - four posts and M3 screws - base floor - walls - clamp screws
- saddle and strap - hide. The two plates are thin-plate finite elements (12 numbers per element). The IMU is a rigid body on 3D beams.
Positions come from platform/cad. The shell's walls count as fixed; the pod as a whole on the hide is a separate sum at the end.
"""
from pathlib import Path
import sys

import numpy as np
from scipy.linalg import eigh
from scipy.sparse import coo_matrix, csc_matrix
from scipy.sparse.linalg import eigsh

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "platform" / "cad"))
import pods

FR4 = dict(E=20000.0, nu=.15, rho=1.85e-9)                    # MPa, t/mm3. Handbook range 18 to 24 GPa
PETG = dict(E=pods.PETG_E, nu=.38, rho=1.27e-9)               # the platform's own figure for printed PETG
BRASS, NYLON = 100e3, 2.5e3                                    # MPa, handbook
MASS = {"carrier": 29e-6, "kit": 20e-6, "harness": 5e-6, "imu": 2e-6}      # t. parts.py estimates; harness plug and the wire it carries
RATES = {"52 Hz stream": 26.0, "208 Hz burst filtered at a quarter": 52.0, "208 Hz burst": 104.0, "417 Hz burst": 208.5}      # accelerometer band: half its rate, or a quarter with LPF2 (DS13012 Table 61)

on = pods.on_carrier
STANDOFFS = [on(26.5 + 25.4 - x, 33.5 + 15.24) for x in (2.54, 22.86)]
PINS = [on(26.5 + 25.4 - 2.54 - 2.54 * k, 33.5 + 2.54) for k in range(9)]
IMU_MID = on(26.5 + 12.7, 33.5 + 8.89)
C0, C1 = on(0, 0), on(*pods.CARRIER[:2])


def lines(a, b, keep, step):
    """Grid lines from a to b that pass through every kept coordinate."""
    marks = sorted({round(v, 4) for v in [a, b, *[k for k in keep if a < k < b]]})
    marks = [v for i, v in enumerate(marks) if i == 0 or v - marks[i - 1] > .3]
    return np.concatenate([np.linspace(p, q, max(1, round((q - p) / step)) + 1)[:-1] for p, q in zip(marks, marks[1:])] + [[marks[-1]]])


def element(a, b, t, E, nu, rho):
    """Rectangular thin-plate element a by b. Per corner: w, dw/dx, dw/dy."""
    P = [(0, 0), (1, 0), (0, 1), (2, 0), (1, 1), (0, 2), (3, 0), (2, 1), (1, 2), (0, 3), (3, 1), (1, 3)]

    def d(x, y, i, j):
        out = []
        for p, q in P:
            c = 1.0
            for k in range(i):
                c *= p - k
            for k in range(j):
                c *= q - k
            out.append(c * x ** max(p - i, 0) * y ** max(q - j, 0))
        return out
    A = np.linalg.inv(np.array([d(x, y, *o) for x, y in ((0, 0), (a, 0), (a, b), (0, b)) for o in ((0, 0), (1, 0), (0, 1))]))
    D = E * t ** 3 / 12 / (1 - nu ** 2) * np.array([[1, nu, 0], [nu, 1, 0], [0, 0, (1 - nu) / 2]])
    g, w = np.polynomial.legendre.leggauss(4)
    K, M = np.zeros((12, 12)), np.zeros((12, 12))
    for gx, wx in zip(g, w):
        for gy, wy in zip(g, w):
            x, y, s = a * (gx + 1) / 2, b * (gy + 1) / 2, wx * wy * a * b / 4
            B = np.array([d(x, y, 2, 0), d(x, y, 0, 2), 2 * np.array(d(x, y, 1, 1))]) @ A
            N = np.array(d(x, y, 0, 0)) @ A
            K, M = K + s * B.T @ D @ B, M + s * rho * t * np.outer(N, N)
    return K, M


class Plate:
    def __init__(self, xs, ys, t, mat, first=0, found=0.0, thick=0.0):
        self.xs, self.ys, self.first = xs, ys, first
        self.K, self.M = [], []
        for i in range(len(xs) - 1):
            for j in range(len(ys) - 1):
                mid = (xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2
                more = thick if C0[0] < mid[0] < C1[0] and C0[1] < mid[1] < C1[1] else 0.0
                k, m = element(xs[i + 1] - xs[i], ys[j + 1] - ys[j], t + more, **mat)
                if found and -36.2 < (ys[j] + ys[j + 1]) / 2 < 8.2:
                    k = k + found / (mat["rho"] * t) * m      # strap pressed under the floor
                n = [self.n(i, j), self.n(i + 1, j), self.n(i + 1, j + 1), self.n(i, j + 1)]
                q = [first + 3 * v + e for v in n for e in range(3)]
                self.K.append((q, k)), self.M.append((q, m))
        self.size = 3 * len(xs) * len(ys)

    def n(self, i, j):
        return i * len(self.ys) + j

    def dof(self, x, y):
        i, j = np.abs(self.xs - x).argmin(), np.abs(self.ys - y).argmin()
        assert abs(self.xs[i] - x) < .4 and abs(self.ys[j] - y) < .4, (x, y)
        return self.first + 3 * self.n(i, j)


def beam(E, G, A, I, J, L):
    """3D beam along z, 12 x 12, per end: ux, uy, uz, rx, ry, rz."""
    k = np.zeros((12, 12))
    for (i, j), v in (((2, 8), E * A / L), ((5, 11), G * J / L)):
        k[np.ix_((i, j), (i, j))] += v * np.array([[1, -1], [-1, 1]])
    b = E * I / L ** 3 * np.array([[12, 6 * L, -12, 6 * L], [6 * L, 4 * L * L, -6 * L, 2 * L * L], [-12, -6 * L, 12, -6 * L], [6 * L, 2 * L * L, -6 * L, 4 * L * L]])
    k[np.ix_((0, 4, 6, 10), (0, 4, 6, 10))] += b                # ux with ry
    s = np.diag([1, -1, 1, -1])
    k[np.ix_((1, 3, 7, 9), (1, 3, 7, 9))] += s @ b @ s          # uy with rx
    return k


def modes(standoff=BRASS, pin=0.0, floor="hinged", strap=0.0, extra=(), step=2.0, count=4, bolted=True, posts=(), solid=False, thick=0.0):
    """Natural frequencies in Hz, and the share of the lowest ones that is the IMU board itself. pin: N/mm across and along per pin
    (contact springs). posts: more posts between floor and carrier. solid: a floor that does not bend. thick: more floor under the carrier, mm."""
    holes = [*pods.CARRIER_HOLES, *posts]
    keep = [q for q in (*holes, *STANDOFFS, *PINS)]
    rows = [on(3.5, 0)[1], on(21.28, 0)[1]]
    car = Plate(lines(C0[0], C1[0], [q[0] for q in keep], step), lines(C0[1], C1[1], [q[1] for q in keep] + rows, step), 1.6,
                {**FR4, "rho": MASS["carrier"] / (58.5 * 65 * 1.6)})
    fx, fy = pods.POD_X / 2 - pods.RING, pods.POD_Y / 2 - pods.RING
    mat = {**PETG, "E": PETG["E"] * (1e3 if solid else 1)}
    flo = Plate(lines(-fx, fx, [q[0] for q in holes], 3.5), lines(-fy, fy, [q[1] for q in holes], 3.5), pods.FLOOR, mat, car.size, strap, thick)
    imu = car.size + flo.size                                     # ux uy uz rx ry rz at the middle of its board
    n = imu + 6
    r, c, k, m = [], [], [], []
    for p in (car, flo):
        for (q, a), (_, b) in zip(p.K, p.M):
            i, j = np.meshgrid(q, q, indexing="ij")
            r += [*i.ravel()]; c += [*j.ravel()]; k += [*a.ravel()]; m += [*b.ravel()]

    def put(q, a, store):
        i, j = np.meshgrid(q, q, indexing="ij")
        r.extend(i.ravel()); c.extend(j.ravel())
        k.extend(a.ravel() if store == "k" else 0 * a.ravel()); m.extend(a.ravel() if store == "m" else 0 * a.ravel())
    for x, y in [(x, y) for y in rows for x in on(0, 4.31)[0] + 2.54 * np.arange(20)]:      # the Kit's weight on its 40 pins, none of its stiffness
        put([car.first + 3 * car.n(np.abs(car.xs - x).argmin(), np.abs(car.ys - y).argmin())], np.array([[MASS["kit"] / 40]]), "m")
    for (x, y), g in [(on(59.8, 46.2), MASS["harness"]), *extra]:
        put([car.first + 3 * car.n(np.abs(car.xs - x).argmin(), np.abs(car.ys - y).argmin())], np.array([[g]]), "m")
    a, b, g = 17.78, 25.4, MASS["imu"]
    put(list(range(imu, imu + 6)), np.diag([g, g, g, g * b * b / 12, g * a * a / 12, g * (a * a + b * b) / 12]), "m")

    def tie(x, y, stiff):
        """Beam from the carrier at x, y to the IMU body. The carrier is rigid in its own plane."""
        dx, dy, z = x - IMU_MID[0], y - IMU_MID[1], -.8
        top = np.eye(6)
        top[0, 4], top[0, 5], top[1, 3], top[1, 5], top[2, 3], top[2, 4] = z, -dy, -z, dx, dy, -dx
        low = np.zeros((6, 3))                                    # w, dw/dx, dw/dy to uz, ry = -dw/dx, rx = dw/dy, and the board's face 0.8 up
        low[2, 0], low[4, 1], low[3, 2], low[0, 1], low[1, 2] = 1, -1, 1, -.8, -.8
        T = np.zeros((12, 9))
        T[:6, :3], T[6:, 3:] = low, top
        d = car.dof(x, y)
        put([d, d + 1, d + 2, *range(imu, imu + 6)], T.T @ stiff @ T, "k")
    A, I = .866 * 16 - np.pi * 1.6 ** 2 / 4, .06014 * 256 - np.pi * 1.6 ** 4 / 64            # 4 mm hex, M2 thread through it
    for x, y in STANDOFFS if bolted else ():
        tie(x, y, beam(standoff, standoff / 2.7, A, I, 2 * I, 11.0))
    if pin:
        s = np.zeros((12, 12))
        for q in range(3):                                        # springs at the top of the socket, 8.5 up. The pin is held to the IMU
            s[np.ix_((q, 6 + q), (q, 6 + q))] += pin * np.array([[1, -1], [-1, 1]])
        for q in (3, 4):                                          # and they grip over about 3 mm of the pin, which resists tilting
            s[np.ix_((q, 6 + q), (q, 6 + q))] += pin * 9 * np.array([[1, -1], [-1, 1]])
        for x, y in PINS:
            tie(x, y, s)
    fixed = []
    for i in range(len(flo.xs)):
        for j in range(len(flo.ys)):
            if i in (0, len(flo.xs) - 1) or j in (0, len(flo.ys) - 1):
                d = flo.first + 3 * flo.n(i, j)
                fixed += [d, d + 1, d + 2] if floor == "built in" else [d]
    K, M = (coo_matrix((v, (r, c)), (n, n)).tocsc() for v in (k, m))
    same = {}
    for x, y in holes:                                            # post and screw join floor and carrier
        for e in range(3):
            same[flo.dof(x, y) + e] = car.dof(x, y) + e
    free = [q for q in range(n) if q not in same and q not in set(fixed)]
    at = {q: i for i, q in enumerate(free)}
    pairs = [(q, at[q]) for q in free] + [(q, at[p]) for q, p in same.items()]
    T = csc_matrix((np.ones(len(pairs)), tuple(np.array(pairs).T)), (n, len(free)))
    val, vec = eigsh(T.T @ K @ T, count, T.T @ M @ T, sigma=-1e3)
    f = np.sqrt(np.maximum(val, 0)) / 2 / np.pi
    body = (T @ vec)[imu:imu + 3]                                 # vectors have unit modal mass
    return f, (np.abs(body) ** 2 * MASS["imu"]).sum(0)


HELD = dict(standoff=NYLON, posts=STANDOFFS)                       # an idea: a printed post under each IMU hole, one long screw through both boards


def known_plate():
    """A 100 x 100 x 2 steel plate hinged all round against the textbook answer."""
    p = Plate(np.linspace(0, 100, 17), np.linspace(0, 100, 17), 2.0, dict(E=2.1e5, nu=.3, rho=7.85e-9))
    K, M = np.zeros((p.size, p.size)), np.zeros((p.size, p.size))
    for (q, a), (_, b) in zip(p.K, p.M):
        K[np.ix_(q, q)] += a
        M[np.ix_(q, q)] += b
    held = {3 * p.n(i, j) for i in range(17) for j in range(17) if i in (0, 16) or j in (0, 16)}
    f = [q for q in range(p.size) if q not in held]
    got = np.sqrt(eigh(K[np.ix_(f, f)], M[np.ix_(f, f)], eigvals_only=True, subset_by_index=[0, 0])[0]) / 2 / np.pi
    want = np.pi / 2 * 2 / 1e4 * np.sqrt(2.1e5 * 4 / (12 * 7.85e-9 * .91))
    return got, want


def error(f, fn):
    """How much too large a motion at f reads when the mount rings at fn, undamped."""
    return 1 / (1 - (f / fn) ** 2) - 1 if f < fn else np.inf


if __name__ == "__main__":
    got, want = known_plate()
    print(f"check: hinged steel plate {got:.0f} Hz, textbook {want:.0f}")
    assert abs(got / want - 1) < .02
    print(f"standoffs at {np.round(STANDOFFS, 2).tolist()}, pin row X {PINS[0][0]:.2f}, posts {np.round(pods.CARRIER_HOLES, 2).tolist()}")
    lowest = {}
    for name, kw in {"as drawn, softest: floor hinged at the walls, no help from strap or pins": {},
                     "as drawn, stiffest: floor built in at the walls, strap pressed under it": dict(floor="built in", strap=5.0),
                     "as drawn, softest, but a floor that does not bend": dict(solid=True),
                     "as drawn, softest, nylon standoffs": dict(standoff=NYLON),
                     "as drawn, softest, with Osprey's 9 g receiver": dict(extra=[(on(45.5, 17.7), 9e-6)]),
                     "standoffs left out, nine pins only, 20 N/mm contacts (assumed)": dict(bolted=False, pin=20.0),
                     "standoffs left out, nine pins only, 2 N/mm contacts (assumed)": dict(bolted=False, pin=2.0),
                     "IDEA two more posts, under the IMU, softest": HELD,
                     "IDEA two more posts, under the IMU, stiffest": dict(HELD, floor="built in", strap=5.0),
                     "IDEA floor 1 mm thicker under the carrier, 5 g, softest": dict(thick=1.0)}.items():
        f, share = modes(**kw)
        lowest[name] = f[0]
        print(f"{name}\n     {', '.join(f'{v:.0f} ({s:.0%})' for v, s in zip(f, share))} Hz (share of the movement that is the IMU board)")
    first = next(iter(lowest))
    print(f"finer grid: {modes(step=1.2)[0][0]:.0f} Hz against {lowest[first]:.0f}")
    low, held = lowest[first], lowest["IDEA floor 1 mm thicker under the carrier, 5 g, softest"]
    for k, f in RATES.items():
        print(f"{k}: the mount adds {error(f, low):+.1%} at {f:g} Hz as drawn, {error(f, held):+.1%} with the thicker floor")
    # The whole pod on the cow. Soft tissue is the spring: k = E A / h.
    for E, h, what in ((.02, 15.0, "soft"), (.1, 8.0, "firm")):
        k = E * 2500 / h                                          # 25 cm2 of the saddle bearing: assumed
        print(f"pod on {what} hide ({E * 1000:.0f} kPa, {h:g} mm, 25 cm2, all assumed): {np.sqrt(k / 270e-6) / 2 / np.pi:.0f} Hz in and out, {np.sqrt(k / 3 / 270e-6) / 2 / np.pi:.0f} sideways")
