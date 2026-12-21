"""Closed, rigid, no-loss cavity mode screen. Does not calculate external SPL."""
exec(open(__file__.replace('acoustic.py','verify.py')).read().split('files=[]')[0])
import shapely
from scipy import sparse, ndimage
from scipy.sparse.linalg import eigsh
from math import pi
def eig(mask,h):
 labels,n=ndimage.label(mask)
 mask=labels==np.argmax(np.bincount(labels.ravel())[1:])+1
 ids=np.zeros(mask.shape,dtype=int); count=mask.sum()
 ids[mask]=np.arange(count)
 ii=[];jj=[]
 for axis in range(3):
  u=np.moveaxis(mask,axis,0);v=np.moveaxis(ids,axis,0)
  joint=u[:-1]&u[1:]
  ii.extend(v[:-1][joint]);jj.extend(v[1:][joint])
 A=sparse.coo_matrix((np.ones(len(ii)),(ii,jj)),shape=(count,count)).tocsr()
 L=sparse.csgraph.laplacian(A+A.T).tocsr()
 w=eigsh(L,k=7,sigma=-.001,which='LM',return_eigenvectors=False,v0=np.random.default_rng(42).normal(size=count))
 assert abs(w[0])<1e-7
 return count,343000/(2*pi*h)*np.sqrt(w[1:])
def voxel(objs,h):
 x,y,z=[(np.arange(round(l/h))+.5)*h-l/2 for l in (143,79,26)]
 mask=np.ones((len(x),len(y),len(z)),bool)
 for a in objs:
  x1,y1,z1,x2,y2,z2=a.bounding_box()
  if z2<=3 or z1>=29:continue
  i=slice(*np.searchsorted(x,[x1-.001,x2+.001]));j=slice(*np.searchsorted(y,[y1-.001,y2+.001]))
  for k,Z in enumerate(z+16+.00001):
   if not z1<Z<z2:continue
   inside=np.zeros_like(mask[i,j,k])
   for polygon in a.slice(Z).to_polygons():
    if len(polygon)>2:inside^=shapely.contains_xy(shapely.Polygon(polygon),x[i,None],y[None,j])
   mask[i,j,k]&=~inside
 return mask
rows=[]
for h in (4,3,2.5):
 rect=np.ones((36,20,7),bool)
 count,fr=eig(rect,h)
 assert abs(fr[0]/(343000/(72*h))-1)<.002
 for label,objs in [('empty',[base]),('carrier',P),('no_carrier',[a for i,a in enumerate(P) if N[i] not in ('bay','plug','ear','head')])]:
  count,fr=eig(voxel(objs,h),h)
  row=[label,h,count,round(count*h**3/1000,1),*[round(f,1) for f in fr]]
  print(row,flush=True);rows.append(row)
export('modes.csv','case pitch_mm cells volume_mL f1 f2 f3 f4 f5 f6',rows)
