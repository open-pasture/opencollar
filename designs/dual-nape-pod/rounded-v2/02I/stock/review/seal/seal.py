"""02I passive seal and flex sensitivity, stdlib only. Lengths mm, forces N."""
from pathlib import Path
import csv, itertools, math, struct, hashlib
HERE = Path(__file__).resolve().parent
STOCK = HERE.parents[1]
pi = math.pi

def triangles(name):
    data = (STOCK/name).read_bytes()
    print(name, 'SHA256',hashlib.sha256(data).hexdigest())
    assert 84 + 50*struct.unpack_from('<I',data,80)[0] == len(data)
    return [(row[3:6],row[6:9],row[9:12]) for row in struct.iter_unpack('<12fH',data[84:])]

def line_crossings(tris, axis, u, v):
    """Intersect a generic non-coplanar line with a closed mesh."""
    a,b = (axis+1)%3,(axis+2)%3
    hits=set()
    for p,q,r in tris:
        du,dv=u-p[a],v-p[b]
        ax,ay=q[a]-p[a],q[b]-p[b]
        bx,by=r[a]-p[a],r[b]-p[b]
        den=ax*by-ay*bx
        if abs(den)<1e-10: continue
        l=(du*by-dv*bx)/den
        m=(ax*dv-ay*du)/den
        if l>=-1e-9 and m>=-1e-9 and l+m<=1+1e-9:
            hits.add(round(p[axis]+l*(q[axis]-p[axis])+m*(r[axis]-p[axis]),5))
    return sorted(hits)

def sweep(name, header, cases):
    with (HERE/name).open('w',newline='') as file:
        w=csv.writer(file)
        w.writerow(header.split())
        for row in cases:
            w.writerow([round(x,7) if isinstance(x,float) else x for x in row])

def main():
    cap,base=triangles('cap.stl'),triangles('base.stl')
    with (STOCK/'bounds.csv').open() as f:
        bounds={r[1]:list(map(float,r[2:])) for r in list(csv.reader(f))[1:]}
    assert bounds['tape'][2]==31.8
    # Horizontal X scanlines at mid-cap. Integrate exactly over all Y breaks
    # for the rectilinear slot in the isolated window [-50,-30] x [-16,16].
    ys=sorted({-16,16}|{p[1] for tri in cap for p in tri if -50<p[0]<-30 and abs(p[1])<16})
    gross=unsupported=0
    ys=sorted(set(ys+[-11,11]))
    for lo,hi in zip(ys,ys[1:]):
        y=(hi+lo)/2
        xs=[x for x in line_crossings(cap,0,y,30.25) if -50<x<-30]
        if xs:
            assert len(xs)==2 and -47<=xs[0]<xs[1]<=-33
            area=(hi-lo)*(xs[1]-xs[0])
            print('slot XY interval',xs,[lo,hi], 'area',area)
            gross+=area
            if abs(y)>11: unsupported+=area
    print('solar opening area, unsupported tape area',gross,unsupported)
    assert abs(gross-240)<1e-5 and unsupported<1e-6
    print('cap material Z over LED',line_crossings(cap,2,64.023,0.017))
    for x,y in itertools.product((-65,65),(-31,31)):
        assert not line_crossings(cap,2,x,y)
        print('cap through hole at',x,y,'base solid intervals Z',line_crossings(base,2,x,y))
    print('groove Y crossings',line_crossings(base,1,28.25,0.123))
    for x,y in [(-4.65,-34.8),(4.65,-34.8)]:
        z=line_crossings(base,2,x,y)
        print('blank web Z intervals',x,y,z)
        assert any(start<=.01 and end>=2.99 for start,end in zip(z[::2],z[1::2]))
    print('motor aperture raw shell Z',line_crossings(base,2,0,34.8))
    for x,y in itertools.product((-65,65),(-31,31)):
        z=line_crossings(base,2,x+3.25,y+.01)
        print('local face seal seat Z',x,y,z)
        assert abs(z[-1]-28.6)<1e-4
    # Assumed free gasket and seat range. The compressed cross-section is not a material model.
    local=[]
    for t,seat,lift in itertools.product((.45,.50,.55),(.35,.4,.45),(0,.05,.1,.15)):
        squeeze=1-(seat+lift)/t
        fill=(8**2-5.6**2)*t/((8.6**2-5**2)*seat)
        local.append((t,seat,lift,squeeze,fill))
    sweep('local.csv','assumed_free_mm pocket_mm lift_mm squeeze closed_fill',local)
    for lift in (0,.05,.1,.15):
        print('local lift',lift,'contact lost in',sum(r[2]==lift and r[3]<=1e-8 for r in local),'of 9')
    print('Local fill extrema',min(r[4] for r in local),max(r[4] for r in local),'overfull cases at zero lift',sum(r[2]==0 and r[4]>1 for r in local))
    radius=17.25
    path=2*(149.5+85.5-4*radius)+2*pi*radius
    print('nominal ring path',path)
    rows=[]
    for ID,d,depth,width,lift in itertools.product((133,134,135),(1.9,2,2.1),(1.35,1.5,1.65),(2.75,2.9,3.05),(0,.1,.2,.3,.4,.5)):
        stretch=path/(pi*(ID+d))
        section=d/math.sqrt(stretch)
        squeeze=1-(depth+lift)/section
        fill=pi*section**2/4/(depth*width)
        rows.append([ID,d,depth,width,lift,stretch-1,section,squeeze,fill,section-depth])
        if (ID,d,depth,width,lift)==(134,2,1.5,2.9,0):
            print('nominal',rows[-1])
    sweep('ring.csv','id section depth width lift strain effective_section squeeze closed_fill opening_margin',rows)
    print('ring cases',len(rows))
    for lift in (0,.1,.2,.3,.4,.5):
        s=[r[7] for r in rows if r[4]==lift]
        print('lift',lift,'squeeze %',round(100*min(s),2),round(100*max(s),2),'lost contact',sum(x<=0 for x in s),'of',len(s))
    print('fill range',min(r[8] for r in rows),max(r[8] for r in rows))
    print('first loss at lift',min(r[9] for r in rows))
    beams=[]
    for L,E,(b,h),end in itertools.product((62,130),(800,1500,2400),((12,2.8),(91,4)),('pinned','fixed')):
        I=b*h**3/12
        compliance=(5 if end=='pinned' else 1)*L**4/(384*E*I)
        beams.append([L,E,b,h,end,compliance,.1/compliance,.2/compliance])
    sweep('beam.csv','span E width thickness ends mm_per_N_per_mm load_for_0.10_mm load_for_0.20_mm',beams)
    for row in beams:
        if row[0]==130 and row[1]==1500: print('beam',row)
if __name__=='__main__':main()
