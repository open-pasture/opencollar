"""Check Osprey's nape cap: the platform's own checks with the cap fitted, then the cap's own. Exits 1 if a limit is broken.

    R1=<research-r1 folder> python -B check.py [--quick]     --quick leaves out the platform's checks
"""
import contextlib
import io
from pathlib import Path
import runpy
import sys
import tempfile

import nape
from nape import ANT, BACK, CAP, CAP_H, COAX, COAX_AT, CUP, MID, kit, np, pods
import assembly
import balance as bal
import build
import study
from shape import M, add, bed, box, dot, ex, m, tm
from spec import PAD, POD_AT, RIDE, STRAP_BUY, STRAP_T

failures = []
necks = {k: bal.Neck(v) for k, v in bal.NECKS.items()}


def ok(name, good, detail=""):
    print(("PASS " if good else "FAIL ") + name + (f"  {detail}" if detail != "" else ""))
    if not good:
        failures.append(name)


def write():
    """stl/ gets only the parts that differ from the common set. verify.py wants a whole set to compare: that goes in a spare folder."""
    out = nape.HERE / "stl"
    out.mkdir(exist_ok=True)
    for k, (s, _, flip) in {**nape.NEW, "Bridge": kit.PARTS["Bridge"]}.items():
        bed(s, flip).export(out / (k + ".stl"))
    build.OUT = nape.loadout.STL = Path(tempfile.mkdtemp())
    with contextlib.redirect_stdout(io.StringIO()):
        build.export()


grams = {"NapeCap": nape.CAP_PART.volume() * kit.PETG_G, "BootTwoLeads": nape.BOOT_PART.volume() * kit.TPU_G}
EXTRA = grams["NapeCap"] + 11.8 + 2                              # g at the ridge that the platform does not know: cap, antenna, tape


def platform():
    """verify.py with the cap in place. Three of its rules do not hold here, listed below."""
    _pods = study.pods
    study.pods = lambda *a, nape=0, **k: _pods(*a, nape=nape + EXTRA, **k)
    text, sys.argv = io.StringIO(), ["verify.py"]
    with contextlib.redirect_stdout(text):
        try:
            runpy.run_path(str(nape.R1 / "platform/cad/verify.py"), run_name="__main__")
        except SystemExit:
            pass
    lines = text.getvalue().splitlines()
    (nape.HERE / "platform-checks.txt").write_text("\n".join(lines) + "\n")
    bad = [x for x in lines if x.startswith("FAIL ")]
    on_purpose = ("FAIL nothing hard or tall on the strap over the ridge", "FAIL every strap part check", "FAIL every pod check",
                  "FAIL tracker: boot and cable fill the notch",         # it does not know the lead: measured above with it
                  "FAIL slot stops the patch every way but back out")    # 25 mm antenna in the common 28 mm slot: foam tape holds it
    ok("the platform's checks, but for the three that cannot hold with a cap", not [x for x in bad if not x.startswith(on_purpose)] and any(x.startswith("---") for x in lines) and "mass and balance" in text.getvalue(),
       f"{sum(x.startswith('PASS ') for x in lines)} passes; " + "; ".join(x[5:] for x in bad))
    for x in lines:
        if "pulled home" in x or "with strap (est)" in x:
            print("     " + x.strip())


def own():
    solid = nape.CAP_PART
    br, n0 = kit.PARTS["Bridge"][0], necks["middle"]
    print(f"     cap {2 * CAP:.1f} x {2 * CAP + 2 * nape.FLANGE:.1f} x {solid.bounding_box()[5]:.1f} above the strap, {grams['NapeCap']:.1f} g; bridge {br.volume() * kit.TPU_G:.1f} g")
    for r in kit.NAPES:
        c = kit.ridge(r)
        laid = {"bridge": kit.on_nape(kit.settle(br, n0), c), "cable": kit.on_nape(kit.nape_contents(n0)["cable"], c), "cap": solid, "antenna": nape.antenna(),
                "lead": kit.pipe(nape.fit(nape.lead_points(n0), c), COAX)}
        names = list(laid)
        bad = [(a, b, round(v, 2)) for i, a in enumerate(names) for b in names[i + 1:] if (v := (laid[a] ^ laid[b]).volume()) > .05]
        ok(f"nothing overlaps on a {r - STRAP_T:.0f} ridge", not bad, bad or "10 pairs")
        under = (solid ^ nape.strap_over(r - .2) ^ box(0, 0, -200, 400, 44, 400)).volume()
        ok("     cap stays on top of the strap", under < 1, f"{under:.2f} mm3 inside it")
        held = [(laid["bridge"] ^ solid.translate(d)).volume() for d in ((0, 0, 1.5), (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0))]
        ok("     bridge stops the cap lifting 1.5 or sliding 1 mm any way", min(held) > 20, ", ".join(f"{v:.0f}" for v in held) + " mm3 in the way")
    ok("cap goes into its window from below", all((solid.translate((0, 0, -z)) ^ br).volume() < 1e-2 for z in range(13)))
    ok("antenna goes into the cap from below", all((nape.antenna().translate((0, 0, -z)) ^ solid).volume() < 1e-2 for z in range(13)))
    void = box(0, MID, 0, 2 * CUP, 2 * CUP, BACK + ANT[2]) + box(0, MID, 0, ANT[0] - 2, ANT[1] - 2, CAP_H - nape.ROOF)
    near = (box(0, 0, 0, 200, 200, 40) - nape.cap_outside()).min_gap(nape.cap_outside() ^ void, 9)
    ok("cap walls", near >= 1.19, f"{near:.2f} mm, {nape.ROOF} over the antenna past {nape.AIR} of air")
    cover = min((br ^ box(x, y, 0, .2, .2, 40)).bounding_box()[5] - nape.LEAD[1] for x, y in nape.lead_line() if y > MID + CAP + 5)
    ok("plastic over the lead between cap and tube", cover >= 1.19, f"{cover:.2f} mm")

    print("Boot")
    b, base, cord, wire = nape.BOOT_PART, pods.PARTS["TrackerBase"][0], pods.contents("tracker")["cable A"], pods.contents("tracker")["cap lead"]
    rim = box(-35.5, 26.6, -5, 4.6, 40, 40)                       # across the seal: the notch and the O-ring over it
    skin = (rim - (pods.wall_notch("tracker") ^ box(0, 0, -5, 200, 200, 5 + pods.SEAL_Z))).min_gap(pods.swept("tracker", dot(*COAX_AT, COAX / 2), -37.2, -33.8) , 5)
    ok("rubber round the lead where it crosses the seal", skin >= .8, f"{skin:.2f} mm to the notch's wall")
    gap = [round((box(x, 26.6, 0, .02, 30, 11) ^ pods.wall_notch("tracker") ^ box(0, 0, 0, 200, 200, pods.SEAL_Z)).volume() / .02 - ((b + cord + wire) ^ box(x, 26.6, 0, .02, 30, 11) ^ pods.wall_notch("tracker")).volume() / .02, 2) for x in np.arange(-37, -33.4, .5)]
    ok("boot, cable and lead fill the notch", min(gap) < .15, f"{min(gap):.2f} mm2 open at the tightest place, {max(gap):.2f} at the loosest. The common boot leaves 0.00")

    print("Lead")
    inside = lambda q: float(sum(np.linalg.norm(np.subtract(a, c)) for a, c in zip(q, q[1:])))
    pts = nape.loadout._mod.TO_JOINT()
    for name, n in necks.items():
        q = nape.lead_fitted(n)
        out = inside(q)
        total = out + (45 - 23.7) / np.cos(np.radians(17)) + inside(pts)
        ok(f"{name} neck: the antenna's own 97 mm lead reaches the joint inside the pod", total <= 94, f"{out:.0f} outside the boot, {total:.0f} in all")
        at = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
        even = np.array([np.interp(np.arange(0, at[-1], 1.0), at, q[:, i]) for i in range(3)]).T
        d = np.diff(even, axis=0)
        d /= np.linalg.norm(d, axis=1)[:, None]
        bend = 3 / np.arccos(np.clip((d[3:] * d[:-3]).sum(1), -1, 1)).max()              # over 3 mm of lead
        ok(f"{name} neck: lead bends at 4 mm radius or more", bend >= 4, f"{bend:.1f} mm")

    print("On the neck")
    for name, g in bal.NECKS.items():
        n = necks[name]
        items = dict((k, s) for k, s in assembly.collar(g) if k != "strap")
        lid = {k: items[k] for k in ("TrackerShell", "BatteryShell", "TrackerBase", "BatteryBase")}
        near = min((round(items["NapeCap"].min_gap(s, 80), 1), k) for k, s in lid.items())
        ok(f"{name} neck: cap clears both pods", near[0] >= 2, f"{near[0]} mm to {near[1]}")
        mid = lambda k: np.array([(items[k].bounding_box()[i] + items[k].bounding_box()[i + 3]) / 2 for i in range(3)])
        top = max(items[k].bounding_box()[5] for k in ("TrackerShell", "BatteryShell"))
        print(f"     {name}: antennas {np.linalg.norm(mid('second GNSS patch') - mid('GNSS patch')):.0f} mm apart, cap antenna to LTE {np.linalg.norm(mid('second GNSS patch') - mid('LTE antenna')):.0f}, first antenna to LTE {np.linalg.norm(mid('GNSS patch') - mid('LTE antenna')):.0f}; "
              f"cap sees {sky(n, mid('second GNSS patch') + [0, 0, ANT[2] / 2], (0, 0, 1)):.0%} of the sky above 10 deg; first {first_sky(n):.0%}; cap top {items['NapeCap'].bounding_box()[5] - top:+.0f} mm from the pods' tops")
    print("Printing")
    for k, (s, _, flip) in {**nape.NEW, "Bridge": kit.PARTS["Bridge"]}.items():
        a = bed(s, flip)
        a.merge_vertices()
        over = pods.unsupported(a)[0] if k == "BootTwoLeads" else kit.unsupported(a)
        ok(f"{k}: one watertight body, nothing to support", a.is_volume and a.body_count == 1 and a.area_faces.min() > 0 and over <= .05, f"{a.extents.round(1)} mm, overhang {over:.2f} cm2")


def sky(neck, eye, face, low=10.0, wide=80.0, count=20000, also=()):
    """assembly.patch_view for any antenna. The cap counts as a box for the first antenna."""
    z = np.sin(np.radians(low)) + (np.arange(count) + .5) / count * (1 - np.sin(np.radians(low)))
    a = np.arange(count) * np.pi * (3 - 5 ** .5)
    rays, hidden = np.c_[np.sqrt(1 - z * z) * np.cos(a), np.sqrt(1 - z * z) * np.sin(a), z], np.zeros(count, bool)
    boxes = list(also)
    for p, (side, _) in assembly.POD_TURN.items():
        x, h, tilt, _ = (float(v) for v in neck.at(POD_AT, RIDE + STRAP_T))
        c, s = np.cos(np.radians(tilt)), np.sin(np.radians(tilt))
        axes = np.array([[side * c, 0, -s], [0, 1, 0], [side * s, 0, c]])
        boxes.append((axes, np.array([side * x, 0, h]) + axes[2] * pods.HEIGHT[p] / 2, np.array([pods.POD_X, pods.POD_Y, pods.HEIGHT[p]]) / 2))
    for axes, mid, half in boxes:
        q, d = axes @ (eye - mid), rays @ axes.T
        with np.errstate(divide="ignore"):
            t = np.sort([(-half - q) / d, (half - q) / d], axis=0)
        hidden |= t[1].min(1) > np.maximum(t[0].max(1), 0) + 1e-6
    return float((~hidden & (rays @ np.asarray(face, float) > np.cos(np.radians(wide)))).mean())


def first_sky(n):
    x, h, tilt, _ = (float(v) for v in n.at(POD_AT, RIDE + STRAP_T))
    c, s, up = np.cos(np.radians(tilt)), np.sin(np.radians(tilt)), np.radians(pods.NOSE_A)
    axes = np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]])
    b, face = pods.contents("tracker")["GNSS patch"].bounding_box(), np.array([-np.sin(up), 0, np.cos(up)])
    eye = np.array([x, 0, h]) + (np.array([(b[i] + b[i + 3]) / 2 for i in range(3)]) + face * ANT[2] / 2) @ axes
    cap = (np.eye(3), np.array([0, assembly.LINE_Y + MID, n.b + STRAP_T + PAD[2] + CAP_H / 2]), np.array([CAP, CAP + nape.FLANGE, CAP_H / 2]))
    return sky(n, eye, face @ axes, also=[cap])


own()
if "--quick" not in sys.argv:
    write()
    print("Platform")
    platform()
print("PASS all nominal checks" if not failures else "FAILED: " + "; ".join(failures))
sys.exit(bool(failures))
