"""R1 platform design study, from Pannier 15A: where the pods sit, how heavy the throat is, and what that breaks.

    python -B study.py        prints a table per question, about 20 s

Everything rests on balance.py: a smooth elliptical neck, a snug collar, no
friction. Lines marked ASSUMED are judgement, not data. Nothing here was measured.
Positive s is the tracker side. "Knock" is slide round the neck, 360 deg = one girth.
"""
import math

import numpy as np

import balance as bal
import spec

G = bal.G
NECKS = {k: bal.Neck(g) for k, g in bal.NECKS.items()}
BAR_G = (math.prod(spec.BAR) - math.pi * spec.BAR_HOLE ** 2 * spec.BAR[2]) * spec.STEEL        # less its four holes
HOLDER = 13.0                                    # printed saddle, screws and nuts, less the bar's rounded edges (verify.py)
THROAT = BAR_G + HOLDER                          # as planned
TRACKER, BATTERY, NAPE, STRAP = 243.0, 314.0, 23.0, 130.0     # g, Falcon, from verify.py, part estimate
POD_H, NAPE_H, THROAT_H = 21.0, 15.0, 13.0       # mass centres above the hide, est from spec thicknesses
OLD_AT, OLD_X = 135.0, 152.0                     # Pannier 11A: pod position and length round the neck
LOAD, USABLE = 300.0, 5600.0                     # mAh/day known load and usable mAh, carrier SPEC section 9: 281 of it is a MAX-M10S, which only Osprey has
GNSS_1HZ = 43.1                                  # mA at 3.7 V with the Kit's GNSS tracking all the time: nRF9151 product specification
SMALL = 20.0 + 1.5 * 24                          # mAh/day: LTE reports as in that section, and two INA228 boards with their lights. Kit and IMU idle currents are not known
PANEL_A, DIRT, PSH37 = 0.22, 0.90, 2.5           # A in full sun per P124, dirt and heat, December sun hours: same section
# ASSUMED: strap tension 0 (hanging loose), 5 (snug) and 15 N (tight). Nylon on hair is commonly taken as 0.2 to 0.4.
TENSIONS, MU = (0.0, 5.0, 15.0), 0.3
EXIT_X = spec.POD_X / 2                         # the leads leave under the pod's upper edge
INSIDE = 80.0                                    # ASSUMED: run inside each pod, long enough to lift the board out
FLEX, SETTING = 0.05, 20.0                       # ASSUMED: slack for strap stretch and bending, and for pods clamped 10 mm off
AWG = {28: 0.2129, 26: 0.1339, 24: 0.0842}       # ohm per metre at 20 C, copper wire tables
CHARGE_A, NTC_B = 0.5, 3950.0
FIRM = 0.2                                       # N. ASSUMED: about 1.6 % of the collar's weight, to stand out from friction and movement


def pods(neck, at=spec.POD_AT, tracker=TRACKER, battery=BATTERY, off=(0.0, 0.0), nape=NAPE):
    """(strap position, g, height) of everything above the throat. off moves the tracker and battery pod further down, mm."""
    return [(at + off[0], tracker, POD_H), (-at - off[1], battery, POD_H), (0.0, nape, NAPE_H)]


def pull(neck, masses, slide=0.0, roll=0.0):
    """Force round the neck, N, toward +s. The even strap adds none. roll turns gravity, degrees."""
    f = 0.0
    for s, g, h in masses:
        _, _, tilt, r = neck.at(s + slide, h)
        f = f + g * 1e-3 * G * np.sin(np.radians(tilt + roll)) * (1 + h / r)
    return f


def trim(neck, masses, throat_g):
    """Slide of the throat weight from bottom centre, mm of strap, that levels the pods.
    Positive moves it past the bottom toward -s. nan if the weight is too light to do it."""
    x = np.linspace(0, neck.girth / 4, 3001)
    need = float(pull(neck, masses))
    enough = np.flatnonzero(np.abs(pull(neck, [(neck.girth / 2, throat_g, THROAT_H)], x)) >= abs(need))
    return math.copysign(x[enough[0]], need) if len(enough) else math.nan


def whole(neck, masses, throat_g, slip=0.0, x=None):
    x = trim(neck, masses, throat_g) if x is None else x
    return masses + [(neck.girth / 2 + (0 if math.isnan(x) else x) + slip, throat_g, THROAT_H)]


def level(neck, masses, throat_g):
    """balance.turn with the throat trimmed: knock (deg), stiffness (N/m), strongest pull home (N).
    All zero if it will not sit level. turn's own pull is the strongest anywhere, which for a light
    throat is the pull away from home, so home is measured here, on the weaker side."""
    m = whole(neck, masses, throat_g)
    at, k, knock, _ = bal.turn(neck, m, STRAP)
    if at is None or abs(at) > 3 or math.isnan(trim(neck, masses, throat_g)):
        return 0.0, 0.0, 0.0
    x = np.linspace(0, knock / 360 * neck.girth, 400)
    return knock, k, min(float((-q * pull(neck, m, q * x)).max()) for q in (-1, 1))


def recover(neck, masses, throat_g):
    """Knock in degrees it comes back from with the throat trimmed. 180 = always, 0 = never sits level."""
    return level(neck, masses, throat_g)[0]


def firm(neck, masses, throat_g):
    """Largest knock, degrees, at which it is still pulled home by FIRM on the weaker side, trimmed. recover()
    only asks for more than zero, so a few grams can move it from 60 to 180 when the pull fades to almost nothing."""
    d = np.arange(5, 181)
    m = whole(neck, masses, throat_g)
    f = np.minimum(*(-q * pull(neck, m, q * d / 360 * neck.girth) for q in (-1, 1)))
    return float(d[np.argmax(f < FIRM)] - 1) if (f < FIRM).any() else 180.0


def rests(neck, masses, roll=0.0):
    """Degrees of girth it turns when let go with the pods level."""
    x = np.linspace(-neck.girth / 2, neck.girth / 2, 4321)
    f = pull(neck, masses, x, roll)
    i = 2160
    way = int(np.sign(f[i]))
    while way and np.sign(f[i % 4320]) == way:
        i += way
    return (i - 2160) / 12


def own_model(girth, masses, tall=42 / 25):
    """Knock, stiffness and strongest pull again, sharing no code with balance.py: Ramanujan's
    perimeter, Runge-Kutta along the curve, and dz/ds = -sin(tilt) (1 + h / R) in place of energy."""
    a = girth / (math.pi * (3 * (1 + tall) - math.sqrt((3 + tall) * (1 + 3 * tall))))
    b, n, t = tall * a, int(girth), [0.0]
    ds = girth / n
    rate = lambda u: 1 / math.hypot(a * math.cos(u), b * math.sin(u))
    for _ in range(n):
        k1 = rate(t[-1])
        k2 = rate(t[-1] + ds * k1 / 2)
        k3 = rate(t[-1] + ds * k2 / 2)
        k4 = rate(t[-1] + ds * k3)
        t.append(t[-1] + ds * (k1 + 2 * k2 + 2 * k3 + k4) / 6)
    s, t = np.arange(n + 1) * ds, np.array(t)
    x = np.linspace(-girth / 2, girth / 2, 4001)
    f = 0
    for at, g, h in masses:
        u = np.interp((at + x) % girth, s, t)
        w = np.hypot(b * np.sin(u), a * np.cos(u))
        f = f + g * 1e-3 * G * b * np.sin(u) / w * (1 + h * a * b / w ** 3)
    mid = 2000
    up, down = f[mid + 8:] > 0, f[mid - 8::-1] < 0                # none at all: it always comes back
    up, down = (np.argmax(q) + 8 if q.any() else mid for q in (up, down))
    return min(up, down) / 4000 * 360, -(f[mid + 4] - f[mid - 4]) / (x[8] - x[0]) * 1e3, float(np.abs(f).max())


def table(title, head, rows, w=8):
    print(f"\n{title}\n" + "".join(f"{h!s:>{w}}" for h in head))
    for r in rows:
        print("".join(f"{c:>{w}.{0 if abs(c) >= 20 or c == int(c) else 2 if abs(c) < 3 else 1}f}" if isinstance(c, (int, float)) else f"{c!s:>{w}}" for c in r))


def check():
    rows = []
    for name, n in NECKS.items():
        m = whole(n, pods(n), THROAT)
        rows += [[name, "balance", *(bal.turn(n, m, STRAP)[i] for i in (2, 1, 3))], [name, "own", *own_model(n.girth, m)]]
    ring = bal.Neck(1070, tall=1)
    m = [(0, 300, 20), (535, 500, 15)]
    r = ring.a
    rows += [["circle", "balance", *[bal.turn(ring, m)[i] for i in (2, 1, 3)]],
             ["circle", "exact", 180, G * (0.5 * (r + 15) - 0.3 * (r + 20)) / r ** 2 * 1e3, G * (0.5 * (r + 15) - 0.3 * (r + 20)) / r]]
    table("0. balance.py against an independent calculation", ["neck", "by", "knock", "N/m", "max N"], rows)


def q1():
    """The trade: a smaller gap shortens the cable but lifts the pods, so the throat must be heavier."""
    gaps, bars = (60, 80, 90, 100, 110, 120, 140, 170), (0.25, 0.375, 0.5)
    rows = []
    for g in gaps:
        at = (g + spec.POD_X) / 2
        rows.append([g, *(firm(n, pods(n, at), BAR_G * b / 0.5 + HOLDER) for b in bars for n in NECKS.values()),
                     *(float(n.at(at)[2]) for n in NECKS.values()), max(n.gap(at, -spec.POD_X / 2) for n in NECKS.values())])
    table("1. Open strap between pods (mm): largest knock with 0.2 N or more pulling home (deg) with a 1/4, 3/8 and 1/2 in thick bar on S M L;\n   lean (deg) S M L; worst edge lift (mm)",
          ["gap", *(f"{k}{b}" for b in ("1/4", "3/8", "1/2") for k in ("S ", "M ", "L ")), *"SML", "lift"], rows)
    rows = []
    for inch in (4, 4.25, 4.5, 4.75, 5, 6):
        g = BAR_G * inch / 4.5 + HOLDER
        rows.append([f"{inch} in", g, *(firm(n, pods(n), g) for n in NECKS.values()), *(abs(trim(n, pods(n), g)) for n in NECKS.values())])
    table("1. Length of a 1/2 in thick bar at the drawn gap: the same knock (deg) S M L, trim slide (mm) S M L", ["bar", "throat", *"SML", *"SML"], rows)


def q2():
    base = {k: (trim(n, pods(n), THROAT), n) for k, n in NECKS.items()}
    rows = [[f"{t:.2f}", *(recover(bal.Neck(g, t), pods(bal.Neck(g, t)), THROAT) for g in bal.NECKS.values()),
             *(level(bal.Neck(g, t), pods(bal.Neck(g, t)), THROAT)[1] for g in bal.NECKS.values())] for t in (1.0, 1.3, 1.5, 1.68, 1.8, 2.0)]
    table("2. Neck height / width: knock (deg) S M L, stiffness (N/m) S M L", ["ratio", *"SML", *"SML"], rows)

    def case(label, **kw):
        m = {k: pods(n, **kw) for k, (_, n) in base.items()}
        return [label, *(abs(rests(n, whole(n, m[k], THROAT, x=x))) for k, (x, n) in base.items()), *(recover(n, m[k], THROAT) for k, (_, n) in base.items())]
    rows = [case("as drawn"), case("tracker 20 up", off=(-20, 0)), case("tracker 20 down", off=(20, 0)), case("battery 20 up", off=(0, -20)),
            case("battery 20 down", off=(0, 20)), case("both 20 up", off=(-20, -20)), case("both 20 down", off=(20, 20)), case("both 20 round", off=(20, -20)),
            case("differ by 25 g", tracker=240, battery=265), case("differ by 125 g", tracker=190, battery=315)]
    for slip in (10, 20):
        rows.append([f"bar slips {slip} mm", *(max(abs(rests(n, whole(n, pods(n), THROAT, q))) for q in (-slip, slip)) for _, n in base.values()), "", "", ""])
    table("2. Trim left as set for the drawing: turns by (deg) S M L; then trimmed again: knock (deg) S M L", ["case", *"SML", *"SML"], rows, 16)

    rows = []
    total = (TRACKER + BATTERY + NAPE + STRAP + THROAT) * 1e-3 * G
    for k, (x, n) in base.items():
        m = whole(n, pods(n), THROAT, x=x)
        at = [min(-q * float(pull(n, m, q * d / 360 * n.girth)) for q in (-1, 1)) for d in (10, 30)]
        most = level(n, pods(n), THROAT)[2]
        # A loop at tension T presses 2 pi T on any closed shape. The weight is added as a rough whole.
        rows.append([k, *at, most, *(most / (2 * math.pi * t + total) for t in TENSIONS)])
    table(f"2. Friction, ASSUMED strap tension: pull home on the weaker side (N) 10 and 30 deg out and at most; coefficient that beats the most at {TENSIONS} N",
          ["neck", "10 deg", "30 deg", "most", *(f"mu {t:.0f}N" for t in TENSIONS)], rows)


def q3():
    total = (TRACKER + BATTERY + NAPE + STRAP + THROAT) * 1e-3 * G
    rows = []
    for p in (0, 30, 60):
        c, s = math.cos(math.radians(p)), math.sin(math.radians(p))
        k = [level(n, pods(n), THROAT) for n in NECKS.values()]
        rows.append([p, *(v[0] for v in k), *(v[1] * c for v in k), *(v[2] * c for v in k), total * s, *(total * s / (2 * math.pi * t + total * c) for t in TENSIONS),
                     max(0, total * (s / MU - c)) / 2 / math.pi])
    table(f"3. Neck pitched head down: knock (deg), stiffness (N/m), strongest pull (N) on S M L; slide force to the head (N);\n   friction that stops it at {TENSIONS} N strap tension; tension needed at friction {MU}",
          ["pitch", *"SML", *"SML", *"SML", "slide", *(f"mu {t:.0f}N" for t in TENSIONS), "T need"], rows)
    rows = [[r, *(max(abs(rests(n, whole(n, pods(n), THROAT), q * r)) for q in (-1, 1)) for n in NECKS.values())] for r in (15, 30, 60, 90)]
    table("3. Neck rolled on its own axis (lying down, reaching): collar turns on the neck by (deg)", ["roll", *"SML"], rows)


def q4():
    rows = []
    for k, n in NECKS.items():
        new = spec.POD_AT
        rows.append([k, OLD_AT, new, float(n.at(OLD_AT)[2]), float(n.at(new)[2]), float(n.at(new)[3]),
                     *(max(n.gap(at, q * w / 2) for q in (-1, 1)) for w, at in ((OLD_X, OLD_AT), (OLD_X, new), (spec.POD_X, OLD_AT), (spec.POD_X, new)))])
    table(f"4. Round the neck: position (mm) old new, lean (deg) old new, hide radius, then worst edge lift (mm); add {spec.RIDE + spec.STRAP_T:.0f} for saddle and strap",
          ["neck", "at old", "at new", "lean old", "lean new", "radius", "152 old", "152 new", "76 old", "76 new"], rows, 9)
    near, far = (spec.POD_Y / 2 + q * abs(spec.STRAP_Y["tracker"]) for q in (-1, 1))
    lift = lambda r, e: r - math.sqrt(r * r - e * e)
    room = spec.RIDE + spec.STRAP_T
    rows = [[r, lift(r, near), lift(r, far), lift(r, spec.POD_Y / 2), max(0, lift(r, far) - room)] for r in (300, 500, 1000)]
    table(f"4. Along the neck, bend radius at the hide: lift (mm) at the near end ({near:.0f} mm from the strap), far end ({far:.0f}), and if the strap were central;\n"
          f"   last column: how far the far end presses in on the inside of the bend after the {room:.0f} mm stand-off",
          ["radius", "near", "far", "central", "digs in"], rows)


def level_sun(lat):
    """Clear-sky December energy on a level panel, arbitrary units, same air model as balance.winter_sun."""
    la, de, h = math.radians(lat), math.radians(-23.44), np.radians(np.arange(-90, 90, 0.5))
    up = math.sin(la) * math.sin(de) + math.cos(la) * math.cos(de) * np.cos(h)
    up = up[up > 0.02]
    return (0.7 ** ((1 / up) ** 0.678) * (up + 0.1)).sum()


def q5():
    rows = []
    for lat in (37, 46):
        psh = PSH37 * level_sun(lat) / level_sun(37)
        for k, n in NECKS.items():
            t = {w: float(n.at(at)[2]) for w, at in (("old", OLD_AT), ("new", spec.POD_AT), ("12A", 0.21 * n.girth))}
            clear = {w: bal.winter_sun([v, -v], lat) for w, v in t.items()}
            grey = 1 + math.cos(math.radians(t["new"]))        # two panels under an even overcast, against one level
            mah = [PANEL_A * DIRT * psh * 1e3 * x for x in (clear["new"], grey)]
            rows.append([lat, k, clear["old"], clear["new"], clear["12A"], clear["new"] / clear["old"], grey, psh, *mah, *(m / LOAD for m in mah)])
    table(f"5. 21 December, both panels against one level panel: clear for 11A, R1, 12A; the third over the first; overcast for R1.\n   Sun hours, harvest (mAh/day) clear and overcast mix, and harvest / {LOAD:.0f} mAh load",
          ["lat", "neck", "11A", "R1", "12A", "ratio", "grey", "PSH", "clear", "grey", "x load", "x grey"], rows)
    print(f"   Reserve without sun: {USABLE / LOAD:.0f} days. Falcon with the Kit's GNSS on at 1 Hz: " + ", ".join(f"{h} h a day {USABLE / (SMALL + GNSS_1HZ * h):.0f} days" for h in (4, 12, 24)))


def q6():
    rows = []
    for k, n in NECKS.items():
        half = spec.POD_AT - EXIT_X
        turn = 2 * math.radians(float(n.at(half)[2]))
        run = 2 * half + (spec.RIDE + spec.CABLE / 2) * turn          # rides a little off the hide
        free = run * (1 + FLEX) + SETTING
        cut = free + 2 * INSIDE
        # One battery + core out, one ground core back: the platform uses the second for thermistor 2.
        rows.append([k, run, free, cut, *(CHARGE_A * r * cut for r in AWG.values()), *(CHARGE_A * r * cut * 2 for r in AWG.values())])
    table("6. Nape run on the hide, with slack, cable cut length (mm); drop at 0.5 A (mV) on the battery core, 28 26 24 AWG, then with ground return",
          ["neck", "run", "free", "cut", *AWG, *AWG], rows)
    longest = rows[2][3]
    print(f"   One length for every neck leaves {longest - rows[0][3]:.0f} mm spare on the small neck.")
    for t in (3.0, spec.STRAP_T):
        room = min(n.gap(spec.POD_AT, -EXIT_X) for n in NECKS.values()) + spec.RIDE + t
        print(f"   {t:.0f} mm strap: {room:.1f} mm between floor and hide at the exit, for a {spec.CABLE} mm cable")
    for g, r in AWG.items():
        v = CHARGE_A * r * longest * 1e-3
        hot = 0.3 - v                                                  # charger stops at 0.3 V on 75 uA; ground drop reads as colder
        print(f"   {g} AWG: ground drop {v * 1e3:.0f} mV makes the charger's hot cut-off {320 ** 2 / NTC_B * math.log(0.3 / hot):.1f} C late")


def q7():
    n = NECKS["middle"]
    m = whole(n, pods(n), THROAT)
    x = np.linspace(-n.girth / 2, n.girth / 2, 4321)
    f = pull(n, m, x)
    stop = [round(float(x[i]) / n.girth * 360) for i in np.flatnonzero((f[:-1] > 0) & (f[1:] <= 0))]
    print(f"\n7. Numbers behind the failure list\n   Middle neck, stable places to stop: {stop} deg")
    print("   Throat weight lost: turns by", ", ".join(f"{abs(rests(v, pods(v))):.0f}" for v in NECKS.values()), "deg on S M L")
    arm = abs(spec.STRAP_Y["tracker"])
    print(f"   Pods hang {arm:.0f} mm off the strap centre: {(TRACKER + BATTERY) * 1e-3 * G * arm:.0f} N mm twist on the strap, "
          f"{BATTERY * 1e-3 * G * arm:.0f} N mm on the battery clamp, at 1 g")
    r = float(NECKS["small"].at(0)[3])
    for t in TENSIONS[1:]:
        print(f"   ASSUMED {t:.0f} N strap tension over the small nape: {t / (r * spec.STRAP_W) * 1e3:.1f} kPa under the strap")


if __name__ == "__main__":
    print(f"Collar {TRACKER + BATTERY + NAPE + STRAP + THROAT:.0f} g est, throat {THROAT:.0f} g, pods {spec.POD_AT:.0f} mm from the ridge, {spec.GAP:.0f} mm of open strap between them")
    for part in (check, q1, q2, q3, q4, q5, q6, q7):
        part()
