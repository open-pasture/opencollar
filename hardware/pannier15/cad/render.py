"""Render the Pannier 15A views into ../images. Needs vtk and pillow as well as requirements.txt."""
from pathlib import Path

from PIL import Image
import numpy as np
import vtk
from vtk.util.numpy_support import numpy_to_vtk, vtk_to_numpy

import assembly
import balance as bal
import pods
import strapkit as kit
from shape import box, mesh
from spec import STRAP_T, STRAP_Y

OUT = Path(__file__).resolve().parent.parent / "images"
SHELL, LIGHT, DARK, SOFT = "#6f8a7b", "#efece2", "#4a5a60", "#c07a4a"
COLOR = {"TrackerBase": SHELL, "BatteryBase": SHELL, "TrackerShell": LIGHT, "BatteryShell": LIGHT,
         "PodSaddle": DARK, "ThroatSaddle": DARK, "ribs": "#c4472f", "throat screws": "#d8d8d2", "Bridge": SOFT,
         "strap": "#33393b", "neck": "#cdbfa9", "carrier": "#1f6f4a", "sockets": "#22292c", "kit": "#b5382f",
         "m10s": "#c8553d", "sma": "#c9a24b", "imu": "#7a4b9a", "harness_plug": "#e8e2cf", "cue_plugs": "#e8e2cf", "pack": "#4f86c0",
         "patch": "#e3b04b", "lte": "#2a9d8f", "panel": "#1d2f4a", "vent": "#22292c", "cable": "#d9822b", 
         "steel": "#a9b2b8", "buzzer": "#b5382f", "haptic": "#3f5fa8", "motor": "#c9a24b", "screws": "#d8d8d2",
         "oring": "#c4472f", "BootTracker": SOFT, "BootBattery": SOFT, "buzzer plugs": "#e8e2cf", "haptic plugs": "#e8e2cf", "old": "#b9b2a4", "neoprene": "#7d7f86", "sound ring": "#7d7f86", "membrane": "#efece2"}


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


def shot(file, items, eye, up=(0, 0, 1), size=(1500, 1000), zoom=1.25, flat=False):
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
    OUT.mkdir(exist_ok=True)
    Image.fromarray(px).resize(size, Image.Resampling.LANCZOS).save(OUT / file, quality=90)
    print(file)


def inside(p):
    """An open pod: base, boot, O-ring and everything bolted to it."""
    skip = ("panel", "spare", "lte", "patch")
    return [(p.title() + "Base", pods.PARTS[p.title() + "Base"][0]), ("oring", pods.oring(p)), ("Boot" + p.title(), pods.SHELLS[p]["Boot" + p.title()])] + \
           [(k, s) for k, s in pods.contents(p).items() if k not in skip]


def main():
    n = bal.Neck(1070)
    whole = assembly.collar(1070, bought=False)
    top = box(0, 0, 0, 700, 700, 400)
    neck = [("neck", assembly.neck_solid(n, 260))]
    shot("collar.jpg", whole + [(k, s) for k, s in assembly.collar(1070) if k == "steel"], (.75, -1, .5), size=(1200, 1500), zoom=1.05)
    shot("nape.jpg", [(k, s ^ top) for k, s in whole + neck], (.3, -1, .4), size=(1600, 1100), zoom=1.25)
    shot("front.jpg", [(k, s ^ top) for k, s in whole + neck], (0, -1, 0), size=(1600, 900), zoom=1.3, flat=True)
    shot("tracker.jpg", inside("tracker"), (-.75, -.45, 1.0), size=(1500, 1000), zoom=1.35)
    shot("battery.jpg", inside("battery"), (-.75, .45, 1.0), size=(1500, 1000), zoom=1.35)
    shot("under.jpg", [("TrackerBase", pods.PARTS["TrackerBase"][0]), ("PodSaddle", kit.PARTS["PodSaddle"][0].translate((0, STRAP_Y["tracker"], 0))),
                       ("strap", box(0, STRAP_Y["tracker"], -STRAP_T, 170, 44.45, STRAP_T)), ("screws", pods.lid_screws("tracker")),
                       ("BootTracker", pods.SHELLS["tracker"]["BootTracker"]), ("cable", pods.contents("tracker")["cable"]), ("vent", pods.contents("tracker")["vent"])], (-.6, -.5, -1), size=(1500, 1000), zoom=1.3)
    parts = {"Bridge": kit.PARTS["Bridge"][0], **kit.nape_contents(n)}
    shot("bridge.jpg", [(k, parts[k]) for k in ("Bridge", "cable")], (-.45, .8, .75), size=(1400, 900), zoom=1.3)
    shot("bridge-under.jpg", list(parts.items()), (.35, .55, -1), up=(0, 1, 0), size=(1400, 1000), zoom=1.3)
    sh, patch = pods.PARTS["TrackerShell"][0], pods.contents("tracker")["patch"]
    away = lambda s, d: s.translate((-d * np.cos(np.radians(pods.NOSE_A)), 0, -d * np.sin(np.radians(pods.NOSE_A))))
    base = [("TrackerBase", pods.PARTS["TrackerBase"][0]), ("panel", pods.contents("tracker")["panel"])]
    shot("nose.jpg", [("TrackerShell", sh), ("patch", away(patch, 40))] + base, (-1, -.75, .45), size=(1500, 1000), zoom=1.3)
    half = box(0, 0, -60, 300, 300, 200) ^ box(0, 150, -60, 300, 300, 200)
    cut = [(k, s ^ half) for k, s in [("TrackerShell", sh), ("patch", patch), ("oring", pods.oring("tracker"))] + base + [(k, s) for k, s in pods.contents("tracker").items() if k in ("carrier", "sockets", "m10s", "imu", "kit")]]
    shot("nose-cut.jpg", cut, (0, -1, 0), size=(1700, 750), zoom=2.1, flat=True)
    upright = lambda s: s.rotate((180, 0, 0))
    shot("lid-ribs.jpg", [("TrackerShell", upright(pods.PARTS["TrackerShell"][0])), ("ribs", upright(pods.RIBS["TrackerShell"]))], (-.5, -.7, -.9), up=(0, 0, 1), size=(1500, 1000), zoom=1.3)
    shot("throat.jpg", [("ThroatSaddle", kit.PARTS["ThroatSaddle"][0]), ("strap", box(0, 0, -STRAP_T, 150, 44.45, STRAP_T)), ("steel", kit.throat_bar()),
                        ("throat screws", kit.throat_screws().translate((0, 0, 26)))], (-.7, -.8, .7), size=(1400, 900), zoom=1.2)


if __name__ == "__main__":
    main()
