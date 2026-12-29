"""Render the Crest 10A views into ../images. Needs vtk and pillow as well as requirements.txt."""
from pathlib import Path
import math

from PIL import Image
import vtk
from vtk.util.numpy_support import numpy_to_vtk, vtk_to_numpy

import crest as c
from crest import M, np

OUT = Path(__file__).resolve().parent.parent / "images"
COLOR = {"CrestBody": "#6f8a7b", "CrestLid": "#efece2", "Saddle": "#4a5a60", "ThroatShoe": "#6f8a7b", "EarBody": "#6f8a7b",
         "EarLid": "#efece2", "EarKeeper": "#4a5a60", "strap": "#33393b", "carrier": "#1f6f4a", "sockets": "#22292c",
         "kit": "#b5382f", "m10s": "#c8553d", "sma": "#c9a24b", "imu": "#7a4b9a", "harness_plug": "#e8e2cf", "cue_plugs": "#e8e2cf",
         "pack": "#4f86c0", "patch": "#e3b04b", "lte": "#2a9d8f", "panel": "#1d2f4a", "vent": "#22292c", "cue_cable0": "#22292c",
         "cue_cable1": "#22292c", "steel": "#a9b2b8", "buzzer": "#b5382f", "haptic": "#3f5fa8", "motor": "#c9a24b", "screws": "#d8d8d2",
         "cord": "#c4472f"}


def actor(name, s):
    a = c.mesh(s)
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
        ren.AddActor(actor(name, s))
    kit = vtk.vtkLightKit()
    kit.AddLightsToRenderer(ren)
    ssao = vtk.vtkSSAOPass()
    ssao.SetRadius(9), ssao.SetKernelSize(128), ssao.SetBias(.05), ssao.BlurOn()
    ssao.SetDelegatePass(vtk.vtkRenderStepsPass())
    if not flat:
        ren.SetPass(ssao)
    b = ren.ComputeVisiblePropBounds()
    mid = [(b[0] + b[1]) / 2, (b[2] + b[3]) / 2, (b[4] + b[5]) / 2]
    cam = ren.GetActiveCamera()
    cam.SetFocalPoint(*mid)
    cam.SetPosition(*[m + 600 * e for m, e in zip(mid, eye)])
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
    Image.fromarray(px).resize(size, Image.Resampling.LANCZOS).save(OUT / file, quality=90)
    print(file)


P = {k: v[0] for k, v in c.PARTS.items()}
CON = c.crest_contents()
strap = c.box(0, 0, -c.STRAP_T, 250, 44.45, c.STRAP_T)
cord = c.ex(c.grow(c.cord, 1.0) - c.grow(c.cord, -1.0), c.RIM - c.GROOVE_D, 2.0)


def up(s, z):
    return s.translate((0, 0, z))


def loop():
    """The collar on the design-centre neck: a 250 x 420 mm ellipse, drawn as an
    illustration. The strap runs flat under each module."""
    a, b = 125 + 12, 210 + 12
    t = np.linspace(0, 2 * np.pi, 4001)
    xz = np.stack([a * np.sin(t), b * np.cos(t)], 1)
    arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(xz, axis=0), axis=1))]

    def at(s):
        i = np.searchsorted(arc, s % arc[-1])
        nx, nz = np.sin(t[i]) / a, np.cos(t[i]) / b
        return xz[i], math.degrees(math.atan2(nx, nz))

    def put(s, d):
        (x, z), ang = at(d)
        return s.rotate((0, ang, 0)).translate((x, 0, z))

    ear = c.EAR_AT
    stations = {0: 34, ear: 20, arc[-1] - ear: 20, arc[-1] / 2: 34}
    line = []
    for s in np.arange(0, arc[-1], 4):
        if any(min(abs(s - k), arc[-1] - abs(s - k)) < v for k, v in stations.items()):
            continue
        line.append((s, *at(s)))
    pts = [(p, ang) for _, p, ang in line]
    for d, half in stations.items():
        (x, z), ang = at(d)
        r = math.radians(ang)
        for u in (-half, half):
            pts.append(((x + u * math.cos(r), z - u * math.sin(r)), ang))
    pts.sort(key=lambda q: math.atan2(q[0][0] / a, q[0][1] / b))
    seg = [c.box(0, 0, -c.STRAP_T, 0.2, 44.45, c.STRAP_T).rotate((0, ang, 0)).translate((x, 0, z)) for (x, z), ang in pts]
    band = c.add((p + q).hull() for p, q in zip(seg, seg[1:] + seg[:1]))
    items = [("strap", band)]
    for k in ("CrestBody", "CrestLid", "Saddle"):
        items.append((k, put(P[k], 0)))
    items.append(("panel", put(CON["panel"], 0)))
    for d, turn in ((ear, 0), (arc[-1] - ear, 180)):
        items += [(k, put(P[k].rotate((0, 0, turn)), d)) for k in ("EarBody", "EarLid", "EarKeeper")]
    items += [(k, put(P[k], arc[-1] / 2)) for k in ("ThroatShoe", "Saddle")] + [("steel", put(c.throat_contents()["steel"], arc[-1] / 2))]
    return items


def main():
    OUT.mkdir(exist_ok=True)
    shot("collar.jpg", loop(), (.75, -1, .42), size=(1300, 1500), zoom=.98)
    shot("crest.jpg", [(k, P[k]) for k in ("CrestBody", "CrestLid", "Saddle")] + [("panel", CON["panel"]), ("strap", strap), ("screws", c.lid_screws())], (.8, -1, .8))
    inner = [(k, v) for k, v in CON.items() if k != "panel"]
    shot("open.jpg", [("CrestBody", P["CrestBody"]), ("cord", cord)] + inner, (0.35, -.55, 1.0), up=(0, 1, 0), size=(1100, 1500), zoom=1.05)
    shot("empty.jpg", [("CrestBody", P["CrestBody"])], (0.35, -.55, 1.0), up=(0, 1, 0), size=(1100, 1500), zoom=1.05)
    shot("stack.jpg", [("Saddle", up(P["Saddle"], -45)), ("strap", up(strap, -20)), ("CrestBody", P["CrestBody"]), ("cord", up(cord, 16))]
         + [(k, up(v, 45)) for k, v in inner if k not in ("lte", "vent", "cue_cable0", "cue_cable1")]
         + [("CrestLid", up(P["CrestLid"], 85)), ("panel", up(CON["panel"], 105)), ("screws", up(c.lid_screws(), 125))], (1, -.75, .55), size=(1300, 1500))
    half = c.box(-200, 0, -100, 400, 400, 300)
    everything = [(k, P[k]) for k in ("CrestBody", "CrestLid", "Saddle")] + list(CON.items()) + [("strap", strap)]
    shot("section.jpg", [(k, s ^ half) for k, s in everything], (1, 0, 0), size=(1700, 520), zoom=4.0, flat=True)
    shot("throat.jpg", [("ThroatShoe", up(P["ThroatShoe"], 40)), ("steel", up(c.throat_contents()["steel"], 8)), ("strap", up(strap, -14)), ("Saddle", up(P["Saddle"], -30)), ("screws", up(c.clamp_screws(), -62))], (1, -.8, -.7))
    e = c.ear_contents()
    shot("ear.jpg", [("EarLid", up(P["EarLid"], 26))] + [(k, up(v, 12)) for k, v in e.items()] + [("EarBody", P["EarBody"]), ("strap", up(c.box(0, 0, -4, 120, 44.45, 4), -10)), ("EarKeeper", up(P["EarKeeper"], -20)), ("screws", up(c.ear_screws(), -42))], (1, -.9, .6))


if __name__ == "__main__":
    main()
