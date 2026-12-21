"""Dimensions in mm. Origin at centre of exterior floor, +Z outward."""
import manifold3d as m, numpy as np, trimesh as tm
from itertools import product, combinations
from pathlib import Path
M=m.Manifold
L,W,H=156,92,33
T=4
lid=list(product((-65,65),(-31,31)))
mount=list(product((-20,20),(-32,32)))
# section stations: z, perimeter inset, corner radius
styles={
 'Pebble':[(0,6,17),(1,3.5,18),(3,1.6,19),(6,.5,20),(10,0,20),(23,0,20),(29,.5,20)],
 'Keel':[(0,6,9),(8,0,12),(14,0,12),(25,1,12),(29,1,12)],
 'Arc':[(0,3,24),(3,1,26),(6,0,29),(12,0,29),(21,1,28),(29,1,27)]}
def box(x,y,z,l,w,h):
 return M.cube((l,w,h)).translate((x-l/2,y-w/2,z))
def pin(x,y,z,d,h):
 return M.cylinder(h,d/2,quality=48).translate((x,y,z))
def rr(l,w,r,z,h):
 return m.CrossSection.square((l-2*r,w-2*r),True).offset(r,quality=96).extrude(h).translate((0,0,z))
def loft(rows):
 rings=[]
 for z,i,r in rows:

  rings.append(np.array([(np.cos(t)*r+sx*(L/2-i-r),np.sin(t)*r+sy*(W/2-i-r),z)
    for j,(sx,sy) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]) for t in np.linspace(j*np.pi/2,(j+1)*np.pi/2,25)]))
 return M.batch_boolean([M.hull_points(np.vstack(pair)) for pair in zip(rings,rings[1:])],m.OpType.Add)
def shells(style):
 rows=styles[style]
 _,i,r=rows[-1]
 base=loft(rows)-rr(143,79,21,3,28)
 # outside perimeter cord, concentric with seam
 def track(d):return rr(L-2*(i+d),W-2*(i+d),r-d,27.5,2)
 groove=track(1.3)-track(4.2)
 cap=loft([rows[-1],(30,i,r),(31,i+.3,r-.3),(32,i+1,r-1),(33,i+3,r-3)])
 for x,y in lid:
  base+=pin(x,y,2.9,11,26.1)
  base-=pin(x,y,23,4,7)
  cap=cap-pin(x,y,28,3.4,6)-pin(x,y,31,6.6,3)
 base-=groove
 # integrated external plinth, blind bores opening inward
 base+=rr(58,78,9,-8,8.5)
 plate=rr(58,78,9,-13-T,5)
 for x,y in mount:
  base-=pin(x,y,-9,4,7)
  plate=plate-pin(x,y,-14-T,3.4,7)-pin(x,y,-14-T,6.6,3)
 solar=cap-box(0,0,31.8,116,69,3)-box(-41,-4,28,9,16,6)
 return dict(base=base,solar=solar,blank=cap,plate=plate)
def cargo(role):
 if role=='C':
  # close fit to cavity, lid traps raised frame, inward flange captures slab
  rim=rr(142,78,20.5,3,25.6)-rr(137,73,18,2,28)
  for x,y in lid:rim-=pin(x,y,2,12.4,28)
  cage=rr(111,51,3,3,14)-box(0,0,2,105,45,12.6)-box(0,0,14,96,36,5)
  for x,y in product((-35,35),(-1,1)):
   cage+=box(x,y*30.5,3,5,15,7)
  for x,y in product((-1,1),(-1,1)):
   cage+=box(x*61,y*13,3,16,5,7)
  return dict(steel=box(0,0,3,104,44,11),keeper=rim+cage)
 p=dict(cell=pin(0,0,-34.5,18.4,69).rotate((0,90,0)).translate((-16,-27,13.5)),
 charger=box(-38,0.5,4,38.1,33.02,7),panel=box(0,0,32.2,113.5,66.5,3.1),
 feed=box(-41,-4,22,8,14,10.2),JST=box(-12,1,4,13,14,8))
 if role=='A':
  p.update(kit=box(-25,28.6,4,55.88,20.32,7.5),GNSS=box(41,-10,4,30.5,44.2,8),
   IMU=box(15,19,4,17.8,25.4,4),patch=box(51.5,0,21,35,35,7),
   LTE=box(5,31,27,45,12,1),coax=box(41,19,4,10,13,9))
 p.update(solarLead=box(-41,-4,12,4,4,10),batteryLead=box(-9,-12,10,4,10,3),cellTail=box(21,-20,12,4,17,3),cellRun=box(6.75,-10,12,27.5,3,3))
 if role=='A':
  p.update(USB=box(-54.2,28.6,6,2.5,9,4),patchLead=box(41,16,13,4,3,8),
           harness=box(-1,5,14,52,5,4))
 return p
def mesh(s):
 a=s.to_mesh()
 return tm.Trimesh(a.vert_properties[:,:3],a.tri_verts)
def check():
 Path('stl').mkdir(exist_ok=True)
 for style in styles:
  parts=shells(style)
  for role in 'ABC':
   group={k:v for k,v in parts.items() if k!=('solar' if role=='C' else 'blank')}
   group.update(cargo(role))
   group['belt']=box(0,0,-8-T,90,50.8,T)
   for j,(x,y) in enumerate(lid):group['tool'+str(j)]=pin(x,y,31,6,15)
   for j,(x,y) in enumerate(mount):
    group['mountTool'+str(j)]=pin(x,y,-40,6,29-T)
    group['shaft'+str(j)]=pin(x,y,-11-T,3,12 if T==4 else 10)
   for j,(x,y) in enumerate(lid):
    group['lidShaft'+str(j)]=pin(x,y,25,3,6)
   for width in (44.45,50.8):
    strap=box(0,0,-8-T,90,width,T)
    assert all((strap^v).volume()<1e-5 for k,v in group.items() if k!="belt")
   hits=[(a,b,round(v,4)) for a,b in combinations(group,2) if (v:=(group[a]^group[b]).volume())>1e-5]
   print(style,role,'hits',hits,'PETG g',round(sum(group[k].volume() for k in group if k in parts or k=='keeper')*.00127,2))
   assert not hits,hits
  if style=='Pebble' and T==4:
   parts.update(keeper=cargo('C')['keeper'])
   for name,s in parts.items():
    a=mesh(s)
    a.apply_translation(-a.bounds[0])
    path='stl/'+name+'.stl'
    a.export(path)
    b=tm.load(path)
    assert b.is_volume and b.body_count==1 and b.area_faces.min()>0 and abs(b.volume-s.volume())<.1
    print(name,b.extents,b.is_volume,b.body_count,b.area_faces.min(),round(b.volume*.00127,2))
if __name__=='__main__':
 for T in (4,3):
  print('strap thickness',T)
  check()
