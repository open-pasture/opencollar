from model import *
import vtk as v
from vtk.util.numpy_support import numpy_to_vtk,vtk_to_numpy
from PIL import Image,ImageDraw,ImageFont
import math
ink='#243442'
colors=dict(base='#506170',plate='#364859',solar='#ecdfc5',blank='#ecdfc5',panel='#192c44',belt='#33414b',bolt='#41464b',line='#495f73',cell='#608fb4',charger='#3f8475',kit='#be5342',GNSS='#b25345',patch='#e5b360',steel='#aab5be',keeper='#ef945f')
win=v.vtkRenderWindow()
win.SetOffScreenRendering(1)
ren=v.vtkRenderer()
win.AddRenderer(ren)
ren.SetBackground(.965,.959,.94)
def scene(objects,size,eye,span):
 ren.RemoveAllViewProps()
 for name,s in objects:
  a=mesh(s)
  poly=v.vtkPolyData()
  pts=v.vtkPoints()
  pts.SetData(numpy_to_vtk(a.vertices.copy(),deep=True))
  poly.SetPoints(pts)
  tri=v.vtkCellArray()
  tri.SetData(3,numpy_to_vtk(a.faces.ravel().copy(),deep=True,array_type=v.VTK_ID_TYPE))
  poly.SetPolys(tri)
  norm=v.vtkPolyDataNormals()
  norm.SetInputData(poly)
  norm.SetFeatureAngle(38)
  mapper=v.vtkPolyDataMapper()
  mapper.SetInputConnection(norm.GetOutputPort())
  obj=v.vtkActor()
  obj.SetMapper(mapper)
  prop=obj.GetProperty()
  prop.SetColor(*[int(colors.get(name,'#cda475')[i:i+2],16)/255 for i in (1,3,5)])
  prop.SetAmbient(.28);prop.SetDiffuse(.79);prop.SetSpecular(.19);prop.SetSpecularPower(28)
  ren.AddActor(obj)
 cam=ren.GetActiveCamera()
 cam.ParallelProjectionOn();cam.SetParallelScale(span/2)
 center=np.array([0,0,0]);cam.SetPosition(*(center+eye));cam.SetFocalPoint(*center);cam.SetViewUp(*( (0,0,1) if eye[2]==0 else (0,1,0) ))
 ren.ResetCameraClippingRange()
 win.SetSize(*[2*i for i in size]);win.Render()
 grab=v.vtkWindowToImageFilter();grab.SetInput(win);grab.ReadFrontBufferOff();grab.Update()
 data=vtk_to_numpy(grab.GetOutput().GetPointData().GetScalars())
 return Image.fromarray(data.reshape(size[1]*2,size[0]*2,3)[::-1]).resize(size,Image.Resampling.LANCZOS)
