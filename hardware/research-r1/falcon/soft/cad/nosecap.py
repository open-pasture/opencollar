"""A soft, replaceable cap for the GPS nose. TPU, 1.6 mm. It slides on from the tip and clicks over two small catches.
It is against scuffs and small knocks. It does not make the nose stronger."""
import here, sys
from pods import *
T,GAP_,UP,END=1.6,.2,-9.0,1.8        # wall, room round the nose, how far up the slot it reaches, thickness over the tip
def cap():
    w,t=PATCH[1]/2+SLOT_FIT,PATCH[2]+.4+SLOT_AIR+SLOT_ROOF
    skin=add([dot(sy*w,0,SLOT_WALL) for sy in (-1,1)]+[dot(sy*(w+SLOT_WALL-NOSE_R),t-NOSE_R,NOSE_R) for sy in (-1,1)]).hull()
    skin=(skin+CS.square((LEAD_SLOT[0]+2.8,LEAD_SLOT[1]+LEAD_SLOT[2]+1),True).translate((0,.5-(LEAD_SLOT[1]+LEAD_SLOT[2])/2))).hull()
    x0=-PATCH[0]-SLOT_MOUTH
    body=lambda g,a,b: grow(skin,g).extrude(b-a).rotate((90,0,90)).translate((a,0,0))
    # the nose as it is, grown by the room: its low corner and its bevel are followed too
    core=nosed(body(0,x0,40))
    q=NOSE_TIP; bev=CS([[(x0-1,t-q-1),(x0+q+1,t+1),(x0-1,t+1)]]).extrude(99).rotate((90,0,0)).translate((0,49,0))
    core=(nosed(body(0,x0,40)-bev)^box(NOSE_AT[0]+1.5-50,NOSE_Y,NOSE_LOW,100,99,60))
    hull=lambda g: core.minkowski_sum(M.sphere(g,16))
    s=hull(T+GAP_)-hull(GAP_)
    s=s^nosed(box((UP-60)/2,0,-60,60+UP,99,160))
    keep=PARTS["TrackerShell"][0]
    s-=ex(grow(outline,1.0),-9,60)                                  # stays off the pod's side
    web=nose()-core.minkowski_sum(M.sphere(.05,8)); s-=(web^box(-POD_X/2-15,NOSE_Y,-9,30,99,60)).minkowski_sum(M.sphere(.35,10)) if not web.is_empty() else M()
    nx,nz,up=NOSE_NIB
    for sy in (-1,1): s-=nosed(box(nx+.3,sy*(w+SLOT_WALL+1),nz-2.6,4.0,6,5.2))      # windows the catches click into
    s-=nosed(box(x0,0,-LEAD_SLOT[1]-6,12,2.5,9))                                    # drain at the lowest edge
    return max(s.decompose(),key=lambda q:q.volume())
if __name__=="__main__":
    from pathlib import Path
    c=cap(); sh,b=PARTS["TrackerShell"][0],PARTS["TrackerBase"][0]
    print("cap",round(c.volume()*.00121,1),"g solid, overlaps shell",round((c^sh).volume(),2),"base",round((c^b).volume(),2),"boot",round((c^SHELLS["tracker"]["BootTracker"]).volume(),2),"nose out to",round(-POD_X/2-c.bounding_box()[0],1))
    a=nosed(M()) 
    for d in (0,1,2,4,8,16): 
        dx,dz=-d*math.cos(math.radians(NOSE_A)),-d*math.sin(math.radians(NOSE_A)); m_=c.translate((dx,0,dz)); print("  pulled",d,"mm: in the way",round((m_^sh).volume(),1))
    q=c.rotate((0,90-NOSE_A,0)) ; q=c.translate((-NOSE_AT[0],0,-NOSE_AT[1])).rotate((0,NOSE_A,0)).rotate((0,-90,0))
    a=mesh=bed(q); a.merge_vertices(); print("  watertight",a.is_volume,a.body_count,a.extents.round(1),"unsupported",unsupported(a)); 
    if len(sys.argv)>2: a.export(Path(sys.argv[2])/"NoseCap.stl")
