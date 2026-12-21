"""Mechanical screening only. Run python3 -I screen.py. All dimensions in mm."""
import csv
import math as m
import struct
from pathlib import Path
here = Path(__file__).resolve().parent
stock = here.parents[1]
with (stock/'bounds.csv').open() as fp:
    data = list(csv.reader(fp))[1:]
def rows(name):
    return [tuple(map(float,x[2:])) for x in data if x[1] == name]
def one(name):
    a,=rows(name)
    return a

def stl_edges(name):
    raw=(stock/(name+'.stl')).read_bytes()
    n,=struct.unpack_from('<I',raw,80)
    assert len(raw)==84+50*n
    points=set()
    for i in range(n):
        tri=[struct.unpack_from('<3f',raw,96+i*50+j*12) for j in range(3)]
        points.update(tuple(sorted((a,b))) for a,b in zip(tri,tri[1:]+tri[:1]))
    # For steady roll +/-3°, surfaces above Z=-14 cannot lead the pad or blank.
    return [pair for pair in points if min(p[2] for p in pair)<-14]

def surface(edges,r,s,c):
    # Minimum z' + cylinder sag. Linear z' on each triangle, so one
    # minimum lies on an edge. Evaluate both ends and stationary point.
    best=1e9
    for (x,y,z),(u,v,w) in edges:
        a,b=c*z-s*y,c*w-s*v
        best=min(best,a+r-m.sqrt(r*r-x*x),b+r-m.sqrt(r*r-u*u))
        if x!=u:
            slope=(b-a)/(u-x)
            q=-slope*r/m.hypot(1,slope)
            if x<q<u:
                best=min(best,a+slope*(q-x)+r-m.sqrt(r*r-q*q))
    return best

def save(file,header,lines):
    with (here/file).open('w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(header.split())
        writer.writerows(lines)
edges={k:stl_edges(k) for k in ['pad','blank','plate','base']}
cases=[]
for size in [749,1025,1300]:
    r=size/(2*m.pi)
    for step in range(-12,13):
        roll=step*.25
        s,c=m.sin(m.radians(roll)),m.cos(m.radians(roll))
        heights={k:surface(v,r,s,c) for k,v in edges.items()}
        # Compare as-modeled pad and a virtual pad shortened to the blank plane.
        for shoulder,offset in [('blank',0), ('flush_reference',1.5)]:
            h={k:heights[k] for k in ('base','pad','blank')}
            h['pad']+=offset*c
            for compressed in (3,4):
                h['plate']=heights['plate']+(4-compressed)*c
                first=min(h.values())
                gap=h['pad']-first
                if step==0:
                    expect=0
                    assert abs(gap-expect)<1e-5
                cases.append((size,roll,compressed,shoulder,'+'.join(k for k,v in h.items() if v-first<1e-5),round(gap,5),round(h['plate']-first,5)))
save('fixture.csv','circumference_mm roll_deg strap_mm shoulder first_surface minimum_pad_gap_mm minimum_plate_gap_mm',cases)
print('Fixture sweep',len(cases))
for a in cases:
    if a[0]==1025 and a[1] in [-2,-1,0,.5,1,1.25,2] and a[2]==4:print(a)
for kind in ('flush_reference','blank'):
    for roll in (0,-1,1):
        gaps=[x[5] for x in cases if x[1]==roll and x[3]==kind]
        print(kind,roll,min(gaps),max(gaps))

for kind in ('flush_reference','blank'):
    selected=[x for x in cases if x[3]==kind]
    touching=[x for x in selected if x[5]<1e-5]
    print(kind,'touching',len(touching),'of',len(selected),'roll range',min(x[1] for x in touching),max(x[1] for x in touching))
cell=one('cell')
lid=one('lid')
print('Cell to lid (ignoring capture)',lid[2]-cell[5],'LED to lid',lid[2]-one('led')[5])
# Circular clip mouth estimated from the design bore. Symmetric insertion, no liner at mouth.
assert abs(cell[3]-cell[0]-68.5)<.01 and abs(cell[4]-cell[1]-19)<.01
assert len(rows('clip'))==2 and len(rows('stop'))==2
top=rows('clip')[0][5]
rise=top-(cell[2]+cell[5])/2
clip_cases=[]
for bore in (19.4,19.6,19.8):
    for d in (18.8,19,19.2):
        throat=2*m.sqrt((bore/2)**2-rise**2)
        clip_cases.append((bore,d,throat,(d-throat)/2,(bore-d)/2-.3))
print('Nominal clip bore, cell OD, throat, spread per arm, residual radial gap after liner',clip_cases[4])
save('capture.csv','bore_mm cell_mm throat_mm insertion_spread_each_mm radial_residual_mm',clip_cases)
print('Axial gaps at stop bounding planes',cell[0]-min(rows('stop'))[3],max(rows('stop'))[0]-cell[3])
g=9.80665
loads=[]
for factor in (1,3,5,10):
    for pod in (.25,.35,.45):
        for mu in (.1,.25,.5):
            f=pod*g*factor
            loads.append((factor,pod,mu,round(f,4),round(f/(2*mu),4),round(f/mu,4)))
    print('Equivalent g',factor)
    for component,mass,area in [('cell',.055,2*9*18),('carrier assumed',.025,2*6*17)]:
        force=mass*g*factor
        print(component,round(force,4),'N',round(1000*force/area,3),'kPa average shear assuming full load transfer')
save('clamp.csv','acceleration_g pod_kg friction inertial_N required_clamp_N_two_faces required_clamp_N_one_face',loads)

# Diagnostic sweep only, after providing a real rigid-to-core bonding path.
# Base excitation transmissibility of a single spring + damper + follower mass.
sweep=[]
for f in [75,125,175,225]:
    for fn in [50,100,150,200,250,350]:
        for zeta in [.1,.3,.6]:
            ratio=f/fn
            t=m.hypot(1,2*zeta*ratio)/m.hypot(1-ratio**2,2*zeta*ratio)
            sweep.append((f,fn,zeta,round(t,5)))
save('sensitivity.csv','input_Hz assumed_natural_Hz assumed_damping absolute_acceleration_ratio',sweep)
print('Follower model extrema across hypothetical grid',min(x[-1] for x in sweep),max(x[-1] for x in sweep))
def volume(name):
    raw=(stock/(name+'.stl')).read_bytes()
    total=0
    for i in range(struct.unpack_from('<I',raw,80)[0]):
        a,b,c,d,e,f,h,j,k=struct.unpack_from('<9f',raw,96+i*50)
        total+=a*(e*k-f*j)+b*(f*h-d*k)+c*(d*j-e*h)
    return total/6000
volumes=[]
for name,qty in [('base',1),('cap',1),('plate',1),('cell-saddle-two-required',2),('rail-two-required',2),('audio-foot-four-required',4),('motor-core',1),('blank',1),('stop',2),('led-stand',1),('spool',1),('keeper',1),('supervisor-foot-two-required',2)]:
    cm3=volume(name)
    assert cm3>0
    volumes.append((name,qty,round(cm3,4),round(cm3*qty*1.27,3)))
save('mass.csv','part count each_cm3 total_g_solid_PETG',volumes)
print('Selected solid PETG set only',sum(row[-1] for row in volumes),'g')
