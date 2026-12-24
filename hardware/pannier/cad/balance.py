"""How a collar turns on a neck. A simple model, not a test on an animal.

The neck is a smooth ellipse and the collar is a snug loop that can slide round
it. Gravity is the only force: no friction, hair, strap stretch or movement. It
compares layouts and shows which way a change pushes. It cannot prove one stays up.
"""
import numpy as np

G = 9.81
NECKS = {"small": 750, "middle": 1070, "large": 1300}   # girth in mm, docs/COLLAR-FIRST-PRINCIPLES.md


class Neck:
    """Section 25 wide by 42 tall, scaled to the girth. Position s is strap length from the ridge."""

    def __init__(self, girth, tall=42 / 25, n=20000):
        t = np.linspace(-np.pi, np.pi, n + 1)
        d = np.r_[0, np.cumsum(np.hypot(np.diff(np.sin(t)), np.diff(tall * np.cos(t))))]
        k = girth / d[-1]
        self.a, self.b, self.girth, self.t, self.s = k, tall * k, girth, t, d * k - girth / 2

    def at(self, s, height=0.0):
        """x, z, tilt from level in degrees, and local radius."""
        s = (np.asarray(s, float) + self.girth / 2) % self.girth - self.girth / 2
        t = np.interp(s, self.s, self.t)
        nx, nz = self.b * np.sin(t), self.a * np.cos(t)
        n = np.hypot(nx, nz)
        return (self.a * np.sin(t) + height * nx / n, self.b * np.cos(t) + height * nz / n,
                np.degrees(np.arctan2(nx, nz)), n ** 3 / (self.a * self.b) ** 2 * self.a * self.b)

    def gap(self, s, reach):
        """How far a flat plate touching at s stands off the neck, reach along it."""
        x0, z0, tilt, _ = self.at(s)
        th = np.radians(tilt)
        e = np.linspace(-160, 160, 6401)
        x, z, _, _ = self.at(s + e)
        along = (x - x0) * np.cos(th) - (z - z0) * np.sin(th)
        ahead = np.r_[True, np.diff(along) > 0]              # stop where the neck turns back under the plate
        mid = len(e) // 2
        lo = mid - np.argmin(ahead[mid::-1]) if not ahead[:mid].all() else 0
        off = -((x - x0) * np.sin(th) + (z - z0) * np.cos(th))
        return float(np.interp(reach, along[lo:], off[lo:]))


def turn(neck, masses, strap=130.0):
    """masses: (strap position, grams, height of its centre above the hide).
    Returns where it settles (mm of slide), stiffness there (N/m), how far it can be
    knocked and still come back (degrees of girth) and the strongest pull home (N)."""
    slide = np.linspace(-neck.girth / 2, neck.girth / 2, 4321)
    loop = [(s, strap / 72, 2) for s in np.linspace(0, neck.girth, 72, endpoint=False)]
    v = sum(g * 1e-3 * G * neck.at(s + slide, h)[1] * 1e-3 for s, g, h in list(masses) + loop)
    f = -np.gradient(v, slide * 1e-3)
    near = np.flatnonzero((f[:-1] > 0) & (f[1:] <= 0) & (np.abs(slide[:-1]) < 60))
    if not len(near):
        return None, 0.0, 0.0, 0.0
    i = near[np.argmin(np.abs(slide[near]))]
    k = -np.gradient(f, slide * 1e-3)[i]
    reach = []
    for step in (1, -1):
        j, n = i + 2 * step, 0
        while n < len(f) and np.sign(f[j % len(f)]) == -step:
            j, n = j + step, n + 1
        reach.append(n)
    # Both ways round meeting at one top-heavy point means it always comes back.
    always = sum(reach) >= len(f) - 12
    return slide[i], k, 180.0 if always else min(reach) / len(f) * 360, float(np.abs(f).max())


def tipping(neck, masses):
    """N of sideways pull per metre of slide from the parts above the throat alone."""
    d = np.array([-2.0, 0.0, 2.0])
    v = sum(g * 1e-3 * G * neck.at(s + d, h)[1] * 1e-3 for s, g, h in masses)
    return -(v[0] - 2 * v[1] + v[2]) / 0.002 ** 2


def winter_sun(tilts, lat=37.0):
    """Clear-sky energy on 21 December against one level panel, averaged over every heading."""
    la, de = np.radians(lat), np.radians(-23.44)
    h = np.radians(np.arange(-90, 90, 2.0))
    up = np.sin(la) * np.sin(de) + np.cos(la) * np.cos(de) * np.cos(h)
    h, up = h[up > 0.02], up[up > 0.02]
    sun = np.c_[-np.cos(de) * np.sin(h), np.cos(la) * np.sin(de) - np.sin(la) * np.cos(de) * np.cos(h), up]
    beam = 0.7 ** ((1 / up) ** 0.678)

    def day(ts):
        total = 0
        for head in np.radians(np.arange(0, 360, 15)):
            for t in np.radians(ts):
                n = np.array([np.sin(t) * np.cos(head), -np.sin(t) * np.sin(head), np.cos(t)])
                total += (beam * (np.clip(sun @ n, 0, None) + 0.1 * (1 + n[2]) / 2)).sum()
        return total
    return day(tilts) / day([0.0])
