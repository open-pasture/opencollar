"""Render the Pannier 11A views into ../images. Needs vtk and pillow as well as requirements.txt."""
from pathlib import Path
import math

from PIL import Image
import vtk
from vtk.util.numpy_support import numpy_to_vtk, vtk_to_numpy

import balance as bal
import pannier as c
from pannier import M, np

OUT = Path(__file__).resolve().parent.parent / "images"
COLOR = {"PodBody": "#6f8a7b", "PodLid": "#efece2", "PodSaddle": "#4a5a60", "ThroatSaddle": "#4a5a60", "ThroatShoe": "#6f8a7b",
         "Bridge": "#c07a4a", "PatchShelf": "#93a89b", "strap": "#33393b", "carrier": "#1f6f4a", "sockets": "#22292c", "kit": "#b5382f",
         "m10s": "#c8553d", "sma": "#c9a24b", "imu": "#7a4b9a", "harness_plug": "#e8e2cf", "cue_plugs": "#e8e2cf", "pack": "#4f86c0",
         "patch": "#e3b04b", "lte": "#2a9d8f", "panel": "#1d2f4a", "vent": "#22292c", "cable": "#d9822b", "steel": "#a9b2b8",
         "buzzer": "#b5382f", "haptic": "#3f5fa8", "motor": "#c9a24b", "screws": "#d8d8d2", "cord": "#c4472f", "neck": "#cdbfa9",
         "spare": "#d9d4c4"}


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
LEFT, RIGHT = c.left_contents(), c.right_contents()
cord = c.ex(c.grow(c.cord, 1.0) - c.grow(c.cord, -1.0), c.RIM - c.GROOVE_D, 2.0)
strap = c.box(0, 0, -c.STRAP_T, 210, 44.45, c.STRAP_T)
RIDE = c.RIDE


def up(s, z):
    return s.translate((0, 0, z))


def place(neck, s, at, height, turn=0):
    """Pod frame to the neck: Z = 0 sits height off the hide at strap position at."""
    x, z, tilt, _ = neck.at(at, height)
    return s.rotate((0, 0, turn)).rotate((0, float(tilt), 0)).translate((float(x), 0, float(z)))


def collar(girth=1070, neck_slice=None):
    """The collar on the model neck. Strap, bridge and cable are drawn following it."""
    n = bal.Neck(girth)
    items = []

    def ribbon(s0, s1, cs, lift, step=3.0):
        """Sweep a small Y, Z cross-section along the strap."""
        s = np.arange(s0, s1 + step, step)
        slab = lambda q: place(n, cs, q, lift(q))
        cut = [slab(q) for q in s]
        return c.add((a + b).hull() for a, b in zip(cut, cut[1:]))

    def lift(q):                                               # the strap climbs onto each saddle
        q = (q + girth / 2) % girth - girth / 2
        d = min(abs(abs(q) - c.POD_AT), abs(abs(q) - girth / 2))
        return RIDE * min(1, max(0, (62 - d) / 30))

    items.append(("strap", ribbon(-girth / 2, girth / 2, c.box(0, 0, 0, 0.2, 44.45, c.STRAP_T), lift)))
    half = c.SLEEVE_L
    items.append(("Bridge", ribbon(-half, half, c.box(0, 0, -1.0, 0.2, 54.2, 6.3), lambda q: 0)
                  + ribbon(-half, half, M.cylinder(0.2, 5.2, quality=32).rotate((0, 90, 0)).translate((0, 0, 6.6)), lambda q: 0)))
    for at, turn in ((c.POD_AT, 0), (-c.POD_AT, 180)):
        items += [(k, place(n, s, at, RIDE + c.STRAP_T, turn)) for k, s in
                  (("PodBody", P["PodBody"]), ("PodLid", P["PodLid"]), ("PodSaddle", P["PodSaddle"]), ("panel", RIGHT["panel"]))]
        reach = np.arange(half - 6, c.POD_AT + c.BORE_X - 11, 2.0)
        pts = [place(n, M.sphere(c.CABLE / 2, 24), math.copysign(q, at), 7.4) for q in reach]
        end = place(n, M.sphere(c.CABLE / 2, 24).translate((c.BORE_X, 0, 0)), at, RIDE + c.STRAP_T, turn)
        items.append(("cable", c.add((a + b).hull() for a, b in zip(pts, pts[1:] + [end]))))
    items += [(k, place(n, s, girth / 2, RIDE + c.STRAP_T)) for k, s in (("ThroatShoe", P["ThroatShoe"]), ("ThroatSaddle", P["ThroatSaddle"]), ("steel", c.throat_contents()["steel"]))]
    if neck_slice:
        t = np.linspace(0, 2 * np.pi, 400, endpoint=False)
        cs = c.CS([np.c_[(n.a - 1.5) * np.cos(t), (n.b - 1.5) * np.sin(t)]])
        items.append(("neck", cs.extrude(neck_slice).translate((0, 0, -neck_slice / 2)).rotate((90, 0, 0))))
    return items


def main():
    OUT.mkdir(exist_ok=True)
    shot("collar.jpg", collar(), (.75, -1, .55), size=(1300, 1500), zoom=1.0)
    shot("nape.jpg", [(k, s ^ c.box(0, 0, 40, 600, 600, 400)) for k, s in collar(neck_slice=230)], (.25, -1, .28), size=(1600, 1000), zoom=1.25)
    body = [("PodBody", P["PodBody"]), ("cord", cord)]
    keep = lambda d: [(k, v) for k, v in d.items() if k not in ("panel", "spare")]
    shot("tracker.jpg", body + [("PatchShelf", P["PatchShelf"])] + keep(LEFT), (-.35, -.75, 1.0), size=(1500, 1000), zoom=1.3)
    shot("battery.jpg", body + keep(RIGHT), (-.35, -.75, 1.0), size=(1500, 1000), zoom=1.3)
    shot("empty.jpg", [("PodBody", P["PodBody"])], (-.35, -.75, 1.0), size=(1500, 1000), zoom=1.3)
    cut = c.box(0, 200, -100, 600, 400, 300)
    whole = [(k, P[k]) for k in ("PodBody", "PodLid", "PodSaddle", "PatchShelf")] + list(LEFT.items()) + [("strap", c.box(0, 0, -4, 70, 44.45, 4))]
    shot("section.jpg", [(k, s ^ cut) for k, s in whole], (0, -1, 0), size=(1700, 560), zoom=2.8, flat=True)
    shot("stack.jpg", [("PodSaddle", up(P["PodSaddle"], -45)), ("strap", up(strap, -20)), *body[:1], ("cord", up(cord, 14)), ("PatchShelf", up(P["PatchShelf"], 34))]
         + [(k, up(v, 48)) for k, v in keep(LEFT) if k not in ("lte", "vent", "cable")]
         + [("PodLid", up(P["PodLid"], 85)), ("panel", up(LEFT["panel"], 100)), ("screws", up(c.lid_screws(), 118))], (-.75, -1, .6), size=(1400, 1400), zoom=1.08)


if __name__ == "__main__":
    main()
