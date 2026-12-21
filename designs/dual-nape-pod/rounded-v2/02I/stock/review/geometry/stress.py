"""Independent what-if tests for modified parts. Run after verify.py."""
exec(open(__file__.replace('stress.py','verify.py')).read().split('files=[]')[0])
# Model 3x OD fillet routing within existing paths. Collisions against original non-wire parts and other re-filleted wires.
def fillet(q,r):
 d=np.diff(q,axis=0);L=np.linalg.norm(d,axis=1);v=d/L[:,None]
 theta=np.arccos(np.clip((v[:-1]*v[1:]).sum(1),-1,1));t=np.r_[0,np.tan(theta/2)*r,0]
 if np.any(t[:-1]+t[1:]>L):return None
 pts=[q[0]]
 for i,ang in enumerate(theta,1):
  if ang<1e-7:continue
  u=v[i-1];w=(v[i]-np.cos(ang)*u)/np.sin(ang)
  first=q[i]-t[i]*u
  for phi in np.linspace(0,ang,1+int(np.ceil(ang/np.deg2rad(10)))):
   pts.append(first+r*(np.sin(phi)*u+(1-np.cos(phi))*w))
 return pts+[q[-1]]
rows=[]
lengths=[]
for multiple in (2,3,5):
 tested=[]
 for name,group,col,od,length,pts in routes:
  poly=fillet(np.asarray(pts),multiple*od)
  if poly is None:
   rows.append([multiple,name,'no_length','-']);continue
  lengths.append((multiple,name,round(np.linalg.norm(np.diff(poly,axis=0),axis=1).sum(),3)))
  balls=[M.sphere(od/2,quality=20).translate(pt) for pt in poly]
  tube=M.batch_boolean([(a+b).hull() for a,b in zip(balls,balls[1:])],m.OpType.Add)
  hits=[f'{j}_{n}' for j,(n,a) in enumerate(parts) if not n.startswith('wire') and interference(a,tube)>1e-5]
  rows.append([multiple,name,'solid_hit' if hits else 'solid_clear',','.join(hits)])
  tested.append((name,tube))
 for (name,a),(n,b) in combinations(tested,2):
  if interference(a,b)>1e-5:rows.append([multiple,name,'wire_hit',n])
print('fillets',[r for r in rows if r[2].endswith('hit')])
export('fillets.csv','radius_OD lead result obstacle',rows)
export('lengths.csv','radius_OD lead length_mm',lengths)
