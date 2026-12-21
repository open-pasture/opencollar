"""Run with CPython 3.13 and rounded-v2/requirements.txt. No CAD writes."""
from pathlib import Path
import sys,os,csv,hashlib
root=Path(__file__).resolve().parent
os.chdir(root.parents[2])
sys.path[:0]=['.','..']
exec(Path('stock.py').read_text().split("with open(out/'routes.csv'")[0])
assert len(parts)==186
def export(name,header,rows):
 with (root/name).open('w') as f:
  w=csv.writer(f);w.writerow(header.split());w.writerows(rows)
def interference(a,b):
 return (a^b).volume()
P=[a for _,a in parts]
N=[k for k,_ in parts]
for r in list(csv.reader(open('stock/bounds.csv')))[1:]:
 i=int(r[0]);assert N[i]==r[1] and np.allclose(P[i].bounding_box(),np.array(r[2:],float),atol=.00006)
files=[]
for span in (45,50,55):
 evm=box(44,26,5,span,span,10)
 print('EVM estimate',span,'outside Y mm',26+span/2-46,'intersections',sorted(set(n for n,p in parts if n!='logic' and interference(evm,p)>1e-5)))
for file in sorted(out.glob('*.stl')):
 obj=tm.load(file)
 assert obj.is_volume and obj.is_watertight and obj.body_count==1 and obj.area_faces.min()>0
 files.append((file.name,round(obj.volume,4),len(obj.faces),hashlib.sha256(file.read_bytes()).hexdigest()))
export('meshes.csv','file volume_mm3 faces sha256',files)
# Service motions. Translate convex pieces in straight lines. Hull is conservative for holes.
def shift(i,vec):return (P[i]+P[i].translate(vec)).hull()
def sweep(ids,vec,against):
 obj=[shift(i,vec) for i in ids]
 return sorted(set(f'{j}_{N[j]}' for a in obj for j in against if j not in ids and interference(a,P[j])>1e-5))
def ids(*names):return [i for i,n in enumerate(N) if n in names]
wires=[i for i,n in enumerate(N) if n.startswith('wire')]
rigid=[i for i in range(len(N)) if i not in wires+ids('lid','panel','tape','gasket','barrier')]
service=[]
for g,group in [('switch',ids('logic')),('charger',list(range(12,35))),('controller',list(range(35,52))),('haptics',list(range(52,71))),('regulator',[99]),('buzzer',list(range(104,109))),('cell',ids('cell','ntc','guard','interface','sensor')),('carrier',ids('bay','plug','ear'))]:
 deps=sweep(group,(0,0,40),rigid)
 lines=sweep(group,(0,0,40),wires)
 service.append([g,','.join(deps),','.join(lines)])
export('extraction.csv','group rigid_crossings wire_crossings',service)
print('Extraction',service)
plugs=[]
for i in ids("ph"):
 for dx in (1,1.5,2,3,4,5,6,8):
  plugs.append([i,dx,','.join(sweep([i],(dx,0,0),rigid)),','.join(sweep([i],(dx,0,0),wires))])
export('plug.csv','index stroke_mm rigid_crossings wire_crossings',plugs)
print('JST',plugs[:6])
# Direct insertion accessibility for hypothetical 6mm driver at buzzer and lid
for name,pts,z,d in [('spool',[(42,-25)],27.7,6),('buzzer',[(47+i,1+j) for i,j in product([-10.16,10.16],repeat=2)],7.6,6),('lid',lid,31,6),('plate',mount,-38,6)]:
 for x,y in pts:
  cyl=pin(x,y,z,d,21.35 if name=='plate' else 40)
  print('tool',name,x,y,[f'{n}_{k}' for n,(k,b) in enumerate(parts) if interference(cyl,b)>1e-5 and not(name in ('buzzer','spool') and k in ['lid','panel','tape'])])
# Re-evaluate small gaps between wires by pair. Uniform motion of each jacket within half gap.
ww=sorted((round(P[i].min_gap(P[j],10),5),i,j) for i,j in combinations(wires,2))
export('wire_gaps.csv','gap_mm i j',ww)
print('minimum wire gaps',ww[:10])
# Maximum radius with circular fillets, holding endpoints and tangent runs on original segments.
bends=[]
for k,bundle,color,od,L0,pts in routes:
 q=np.array(pts);seg=np.diff(q,axis=0);length=np.linalg.norm(seg,axis=1);u=seg/length[:,None]
 turns=np.arccos(np.clip((u[1:]*u[:-1]).sum(1),-1,1))
 c=np.r_[0,np.tan(turns/2),0];rmax=np.min(length/np.maximum(c[:-1]+c[1:],1e-12))
 value=rmax/od
 bends.append([k,bundle,od,L0,round(rmax,3),round(value,3),*[int(value>=n) for n in (2,3,5)]])
 if bundle=='PV':
  # Absolute optimistic upper bound: straight end-to-end line, no obstacles or bend reserve.
  diff=q[-1]-q[0];hmax=np.sqrt(length.sum()**2-diff[:2]@diff[:2])-diff[2]
  print('lid tether',k,'max lift mm',round(hmax,3),'extra lead for 35mm',round(np.linalg.norm(diff+[0,0,35])-length.sum(),3))
print('radius counts',np.sum([r[-3:] for r in bends],axis=0))
export('bend.csv','id group OD_mm length_mm Rmax_mm Rmax_in_OD fits2D fits3D fits5D',bends)
# External motion: unchanged printed base with four threaded seats and 50.8 mm belt.
stack=[]
for t1 in [2.5,3,3.5,3.56,4,4.06,4.5]:
 for width in [44.45,50.8]:
  belt=box(0,0,-8-t1,202,width,t1)
  a=P[0].translate((0,0,4-t1))
  rest=ids('base','tip','blank','flex','core','motor')
  for screw in [10,12]:
   depth=screw-3-t1
   shanks=[pin(x,y,-11-t1,3,screw) for x,y in mount]
   collision=sum(interference(g,P[i]) for i in rest for g in [a,belt,*shanks])
   gap=min(belt.min_gap(g,20) for g in shanks)
   stack.append([t1,width,screw,round(depth,3),round(6-depth,3),round(gap,3),round(collision,5)])
export('clamp.csv','thickness width screw penetration pilot_spare shaft_to_belt total_overlap_mm3',stack)
print('clamp conflicts',[s for s in stack if s[-1]>0])
# Placement screen using 26 translation directions only, no rotation.
def tests(tag,ids,blockers):
 for d in (.1,.2,.3,.5,1.0):
  offending=[]
  for vec in product([-d,0,d],repeat=3):
   if not any(vec):continue
   for i in ids:
    trial=P[i].translate(vec)
    for j in blockers:
     if interference(trial,P[j])>1e-5:offending.append((vec,j))
  yield [tag,d,len(set(x for x,_ in offending)),','.join(sorted({N[j] for _,j in offending}))]
cases=[('thermal card',ids('guard','sensor'),ids('lid','base','ntc','clip','barrier')+wires[:23]),('inhibit card',ids('logic'),ids('socket','lid','chip','cell','base','buzzer','drv')+wires[:23]),('motor',ids('motor'),ids('core')),('battery',ids('cell'),ids('saddle','clip','base','stop')),('LED',ids('led','light'),ids('lid','base')),('regulator',ids('power'),ids('pcb','ph','base','xiao')),('carrier',ids('bay','plug'),ids('lid','base','power','seal')+wires),('core',ids('core'),ids('flex')),('blank',ids('blank'),ids('base')),('plugs',ids('ph'),ids('power','xiao','base'))]
rows=[r for args in cases for r in tests(*args)]
print('placement',rows)
export('placement.csv','assembly per_axis_mm directions_with_overlap_of_26 obstructions',rows)
