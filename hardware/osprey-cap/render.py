"""Pictures of Osprey's nape cap into images/. Needs vtk and pillow.   R1=<research-r1 folder> python -B render.py"""
import nape
from nape import HERE, MID, kit, np, pods
import assembly
import balance as bal
import render
from shape import box

OUT = HERE / "images"
OUT.mkdir(exist_ok=True)
f = render.ImageFont.load_default
render.ImageFont.load_default = lambda _=0: f(34)
render.COLOR.update({"NapeCap": "#efece2", "second GNSS patch": "#e3b04b", "outside lead": "#1b1f20", "lead": "#1b1f20", "antenna": "#e3b04b", "BootTracker": "#c07a4a"})
shot = lambda *a, **k: render.shot(*a, out=OUT, **k)

n = bal.Neck(1070)
whole = assembly.collar(1070)
skin = [(k, s) for k, s in whole if k in ("strap", "steel", "neoprene", "Bridge", "NapeCap", "PodSaddle", "ThroatSaddle") or k.endswith(("Base", "Shell")) or k.startswith(("Boot", "panel "))]
shot("collar.jpg", skin, (.75, -1, .5), size=(1200, 1400), zoom=1.05)
top = box(0, 0, 0, 700, 700, 400)
shot("nape.jpg", [(k, s ^ top) for k, s in skin + [("neck", assembly.neck_solid(n, 260))]], (.35, -1, .55), size=(1600, 1100), zoom=1.3)

cap, br = nape.CAP_PART, kit.PARTS["Bridge"][0]
flat = nape.lead_points(n)[:24]
flat[:, 2] = np.minimum(flat[:, 2], kit.BORE_Z + nape.COAX_AT[1])                # on the bench, before the bridge is bent to the boots
lead = lambda: kit.pipe(np.r_[flat, [[33, flat[-1, 1], flat[-1, 2]]]], nape.COAX)
shot("apart.jpg", [("Bridge", br.translate((0, 0, 34))), ("NapeCap", cap), ("antenna", nape.antenna().translate((0, 0, -24))), ("lead", kit.pipe(nape.lead_points(n)[:-1] * [1, 1, 0] + [0, 0, -22.6], nape.COAX))],
     (.75, -1, .42), size=(1300, 1300), zoom=1.1,
     labels=[("soft bridge, with a window", -31, -27, 35.4), ("hard cap", -14, MID - 14, 7), ("second antenna", -12.7, MID - 12.7, -19), ("its lead", 14, 34, -22), ("cable tube", 28, 38, 41)])
shot("under.jpg", [("Bridge", br), ("NapeCap", cap), ("antenna", nape.antenna()), ("lead", lead())],
     (.0, -.45, -1), up=(0, 1, 0), size=(1500, 1100), zoom=1.25,
     labels=[("antenna", 0, MID, .8), ("cap flange", 10, MID - 16, 0), ("lead", 9, 29, 0), ("slot for the strap", -24, 0, 0), ("cable tube", -28, 41, 0)])
half = box(0, 0, 0, 200, 300, 200).translate((100, 0, -60))
cut = [("NapeCap", cap ^ half), ("antenna", nape.antenna() ^ half), ("Bridge", br ^ half), ("strap", box(0, 0, -4, 160, 44.45, 4) ^ half), ("neoprene", box(0, 0, -9, 66, 64, 5) ^ half), ("cable", kit.pipe([(-60, kit.CABLE_Y, kit.BORE_Z), (60, kit.CABLE_Y, kit.BORE_Z)], kit.CABLE) ^ half), ("lead", lead() ^ half)]
shot("cut.jpg", cut, (-1, 0, .0), size=(1700, 700), zoom=1.75, flat=True,
     labels=[("1.6 mm of plastic", 0, MID + 6, 10), ("antenna", 0, MID - 5, 4), ("cap flange under the bridge", 0, MID - 16.5, .5), ("strap", 0, -20, -2), ("lead", 0, 17.5, 1.5), ("cable", 0, kit.CABLE_Y, kit.BORE_Z), ("soft bridge", 0, MID + 19.5, 2.5)])
shot("tracker-plan.jpg", render.inside("tracker"), (0, 0, 1), up=(-1, 0, 0), size=(1700, 1000), zoom=1.15, flat=True,
     labels=[(t.split(",")[0], *q) for t, *q in render.tags("tracker") if t.split(",")[0] not in ("microSD card", "GNSS lead joint")] + [("cap antenna's lead joint", *nape.loadout._mod.JOINT[:1], nape.loadout._mod.JOINT[1] + 4.5, 18.7)])
