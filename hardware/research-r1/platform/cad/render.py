"""Render the pictures of a collar into its folder's images/. Needs vtk and pillow as well as requirements.txt.

    python -B render.py                          Falcon, and the platform's own views into ../images
    python -B render.py ../../osprey/collar.py   the pods and the collar only
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
import numpy as np
import vtk
from vtk.util.numpy_support import numpy_to_vtk, vtk_to_numpy

import assembly
import balance as bal
import loadout
import parts
import pods
import strapkit as kit
from shape import box, mesh
from spec import STRAP_T, STRAP_Y

OUT = loadout.PLATFORM / "images"
OWN = loadout.FOLDER / "images"
SHELL, LIGHT, DARK, SOFT = "#6f8a7b", "#efece2", "#4a5a60", "#c07a4a"
COLOR = {"TrackerBase": SHELL, "BatteryBase": SHELL, "TrackerShell": LIGHT, "BatteryShell": LIGHT,
         "PodSaddle": DARK, "ThroatSaddle": DARK, "throat screws": "#d8d8d2", "Bridge": SOFT,
         "strap": "#33393b", "neck": "#cdbfa9", "cable": "#d9822b", "steel": "#a9b2b8", "screws": "#d8d8d2",
         "oring": "#c4472f", "BootTracker": SOFT, "BootBattery": SOFT, "neoprene": "#7d7f86",
         **dict.fromkeys(pods.frame(), "#8fa3ad"),
         **{r.name: r.colour for r in [*parts.ROWS, *loadout.ADD]}}


def actor(name, s):
    a = mesh(s)
    poly, pts, tri = vtk.vtkPolyData(), vtk.vtkPoints(), vtk.vtkCellArray()
    pts.SetData(numpy_to_vtk(a.vertices.copy(), deep=True))
    tri.SetData(3, numpy_to_vtk(a.faces.ravel().astype("int64"), deep=True, array_type=vtk.VTK_ID_TYPE))
    poly.SetPoints(pts)
    poly.SetPolys(tri)
    n = vtk.vtkPolyDataNormals()
    n.SetInputData(poly)
    n.SetFeatureAngle(35)
    mapper = vtk.vtkPolyDataMapper()
    mapper.SetInputConnection(n.GetOutputPort())
    act = vtk.vtkActor()
    act.SetMapper(mapper)
    p, h = act.GetProperty(), COLOR[name]
    p.SetColor(*[int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    p.SetAmbient(.25), p.SetDiffuse(.8), p.SetSpecular(.12), p.SetSpecularPower(20)
    return act


def shot(file, items, eye, up=(0, 0, 1), size=(1500, 1000), zoom=1.25, flat=False, labels=(), out=None):
    """labels: [(text, x, y, z), ...] in the drawing's own frame, drawn with a leader to the nearer side of the picture."""
    ren, win = vtk.vtkRenderer(), vtk.vtkRenderWindow()
    win.SetOffScreenRendering(1)
    win.SetMultiSamples(0)
    win.AddRenderer(ren)
    ren.SetBackground(.955, .95, .93)
    for name, s in items:
        if not s.is_empty():
            ren.AddActor(actor(name, s))
    kit_ = vtk.vtkLightKit()
    kit_.AddLightsToRenderer(ren)
    ssao = vtk.vtkSSAOPass()
    ssao.SetRadius(9), ssao.SetKernelSize(128), ssao.SetBias(.05), ssao.BlurOn()
    ssao.SetDelegatePass(vtk.vtkRenderStepsPass())
    if not flat:
        ren.SetPass(ssao)
    b = ren.ComputeVisiblePropBounds()
    mid = [(b[0] + b[1]) / 2, (b[2] + b[3]) / 2, (b[4] + b[5]) / 2]
    cam = ren.GetActiveCamera()
    cam.SetFocalPoint(*mid)
    cam.SetPosition(*[c + 600 * e for c, e in zip(mid, eye)])
    cam.SetViewUp(*up)
    cam.ParallelProjectionOn()
    ren.ResetCamera()
    cam.Zoom(zoom)
    win.SetSize(size[0] * 2, size[1] * 2)
    win.Render()
    grab = vtk.vtkWindowToImageFilter()
    grab.SetInput(win)
    grab.ReadFrontBufferOff()
    grab.Update()
    img = grab.GetOutput()
    w, h, _ = img.GetDimensions()
    px = vtk_to_numpy(img.GetPointData().GetScalars()).reshape(h, w, -1)[::-1, :, :3]
    img = Image.fromarray(px).resize(size, Image.Resampling.LANCZOS)
    if labels:
        note(img, [(text, *screen(ren, q, size)) for text, *q in labels])
    out = out or OUT
    out.mkdir(exist_ok=True)
    img.save(out / file, quality=90)
    print(out.parent.name + "/images/" + file)


def screen(ren, q, size):
    ren.SetWorldPoint(*q, 1)
    ren.WorldToDisplay()
    x, y, _ = ren.GetDisplayPoint()
    return x / 2, size[1] - y / 2


def note(img, points):
    """Labels in two columns, in the order of their points, so that no two leaders cross."""
    d, font, (w, h) = ImageDraw.Draw(img), ImageFont.load_default(23), img.size
    for left in (True, False):
        side = sorted((p for p in points if (p[1] < w / 2) == left), key=lambda p: p[2])
        for k, (text, x, y) in enumerate(side):
            ty = h * (k + .5) / len(side)
            tw = d.textlength(text, font=font)
            tx = 14 if left else w - 14 - tw
            end = tx + tw + 8 if left else tx - 8
            d.line([(end, ty), (x, y)], fill="#1b1f20", width=2)
            d.ellipse([x - 5, y - 5, x + 5, y + 5], fill="#1b1f20")
            d.text((tx, ty - 14), text, fill="#1b1f20", font=font)


def inside(p):
    """An open pod: base, boot, O-ring and everything bolted to it."""
    return [(p.title() + "Base", pods.PARTS[p.title() + "Base"][0]), ("oring", pods.oring(p)), ("Boot" + p.title(), pods.SHELLS[p]["Boot" + p.title()])] + \
           [(r.name, r.solid()) for r in pods.table(p) if r.ride != "shell" and r.name != "near panel plug"]


def tags(p, kinds=("part",)):
    """A label on the top of every part. One that lies under another says so."""
    hidden = ("carrier parts", "spacers", "SIM card", "vent A", "vent B", "sound ring", "sound membrane")
    seen = [(r, r.solid().bounding_box()) for r in pods.table(p) if r.ride != "shell" and r.name not in hidden and (r.kind in kinds or r.name == "GNSS lead joint")]
    out = []
    for r, b in seen:
        x, y = (b[0] + b[3]) / 2, (b[1] + b[4]) / 2
        over = [q.name for q, c in seen if q is not r and c[2] >= b[2] + 4 and c[0] <= b[0] + 1 and c[1] <= b[1] + 1 and c[3] >= b[3] - 1 and c[4] >= b[4] - 1]
        out.append((f"{r.name}, under {over[0]}" if over else r.name, x - (8 if over else 0), y, b[5]))
    return out


def collar_views():
    """What every collar folder gets."""
    n = bal.Neck(1070)
    whole = assembly.collar(1070, bought=False)
    top = box(0, 0, 0, 700, 700, 400)
    neck = [("neck", assembly.neck_solid(n, 260))]
    shot("collar.jpg", whole + [(k, s) for k, s in assembly.collar(1070) if k == "steel"], (.75, -1, .5), size=(1200, 1500), zoom=1.05, out=OWN)
    shot("nape.jpg", [(k, s ^ top) for k, s in whole + neck], (.3, -1, .4), size=(1600, 1100), zoom=1.25, out=OWN)
    for p, y in (("tracker", -1), ("battery", 1)):
        shot(f"{p}-open.jpg", inside(p), (-.75, .45 * y, 1.0), size=(1500, 1000), zoom=1.35, out=OWN)
        shot(f"{p}-plan.jpg", inside(p), (0, 0, 1), up=(-1, 0, 0), size=(1700, 1000), zoom=1.2, labels=tags(p), out=OWN, flat=True)


def main():
    collar_views()
    if loadout.FILE:
        return
    n = bal.Neck(1070)
    shot("under.jpg", [("TrackerBase", pods.PARTS["TrackerBase"][0]), ("PodSaddle", kit.PARTS["PodSaddle"][0].translate((0, STRAP_Y["tracker"], 0))),
                       ("strap", box(0, STRAP_Y["tracker"], -STRAP_T, 170, 44.45, STRAP_T)), ("screws", pods.lid_screws("tracker")),
                       ("BootTracker", pods.SHELLS["tracker"]["BootTracker"]), ("cable A", pods.contents("tracker")["cable A"]), ("vent A", pods.contents("tracker")["vent A"])], (-.6, -.5, -1), size=(1500, 1000), zoom=1.3)
    parts = {"Bridge": kit.PARTS["Bridge"][0], **kit.nape_contents(n)}
    shot("bridge.jpg", [(k, parts[k]) for k in ("Bridge", "cable")], (-.45, .8, .75), size=(1400, 900), zoom=1.3)
    shot("bridge-under.jpg", list(parts.items()), (.35, .55, -1), up=(0, 1, 0), size=(1400, 1000), zoom=1.3)
    sh, patch = pods.PARTS["TrackerShell"][0], pods.contents("tracker")["GNSS patch"]
    away = lambda s, d: s.translate((-d * np.cos(np.radians(pods.NOSE_A)), 0, -d * np.sin(np.radians(pods.NOSE_A))))
    panel, bars = pods.contents("tracker")["panel A"], pods.frame(pods.TOP["tracker"])
    base = [("TrackerBase", pods.PARTS["TrackerBase"][0]), ("panel A", panel), *bars.items()]
    shot("nose.jpg", [("TrackerShell", sh), ("GNSS patch", away(patch, 40))] + base, (-1, -.75, .45), size=(1500, 1000), zoom=1.3)
    half = box(0, 0, -60, 300, 300, 200) ^ box(0, 150, -60, 300, 300, 200)
    cut = [(k, s ^ half) for k, s in [("TrackerShell", sh), ("GNSS patch", patch), ("oring", pods.oring("tracker"))] + base + [(k, s) for k, s in pods.contents("tracker").items() if k in ("carrier", "carrier parts", "IMU", "Connect Kit")]]
    shot("nose-cut.jpg", cut, (0, -1, 0), size=(1700, 750), zoom=2.1, flat=True)
    shot("lid.jpg", [("TrackerShell", sh), ("panel A", panel), *bars.items()], (-.75, -.7, .9), size=(1500, 1000), zoom=1.3)
    out = {"PanelRail +": (16, 0, 14), "PanelRail -": (-16, 0, 14), "PanelEnd +": (0, 16, 14), "PanelEnd -": (0, -16, 14)}
    shot("lid-parts.jpg", [("TrackerShell", sh), ("panel A", panel.translate((0, 0, 45)))] + [(k, s.translate(out[k])) for k, s in bars.items()], (-.75, -.7, .9), size=(1500, 1100), zoom=1.25)
    edge = box(33, 20, pods.TOP["tracker"] - 4.5, 14, .2, 60)                                                           # the frame's edge, cut across the pod
    shot("frame-cut.jpg", [(k, s ^ edge) for k, s in [("TrackerShell", sh), ("panel A", panel), *bars.items()]], (0, -1, 0), size=(1500, 1000), zoom=1.2, flat=True)
    shot("throat.jpg", [("ThroatSaddle", kit.PARTS["ThroatSaddle"][0]), ("strap", box(0, 0, -STRAP_T, 150, 44.45, STRAP_T)), ("steel", kit.throat_bar()),
                        ("throat screws", kit.throat_screws().translate((0, 0, 26)))], (-.7, -.8, .7), size=(1400, 900), zoom=1.2)


if __name__ == "__main__":
    main()
