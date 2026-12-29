import here
import soft as soft2, numpy as np
from soft import *
from assembly import POD_TURN, place, LINE_Y
OK=[]
def ok(n,g,d=""): OK.append(g); print(("PASS " if g else "FAIL ")+n+"  "+str(d))
b,(r,h,path,sec)=bridge(); s,(sec2,c)=shoe(); p=plate(); n=F.n
XZ=lambda cs,y0,y1: ex(cs,y0,y1-y0).rotate((90,0,0)).mirror((0,1,0))
plates=[F.w([[q*(PLATE[0]/2),-STRAP_T]])[0] for q in(-1,1)]
def strap(F):
    e=[F.w([[q*PLATE[0]/2,-STRAP_T]])[0] for q in(-1,1)]
    pts=np.r_[max(F.hide.to_polygons(),key=len),e,[q*[-1,1] for q in e]]
    U=F.taut+F.taut.mirror((1,0))+F.under
    return U,grow(U,STRAP_T-.01)-U
U,st=strap(F)
world={"strap":XZ(st,-STRAP_BUY/2,STRAP_BUY/2).translate((0,LINE_Y,0)),"bridge":b.translate((0,LINE_Y,0)),"hide":XZ(F.hide,-150,150)}
for pod,(side,turn) in POD_TURN.items():
    P=lambda q:place(n,q,side*POD_AT,RIDE+STRAP_T,turn)
    for k,q in pods.SHELLS[pod].items():
        if k not in("panel","gasket"): world[pod+" "+k]=P(q)
    world[pod+" cable"]=P(pods.contents(pod)["cable "+("A" if pod=="tracker" else "B")])
    for k,q in(("shoe",s),("plate",p),("clamp screws",add(screw(x,y,-STRAP_T-3,CLAMP_SCREW) for x,y in CLAMP))): world[pod+" "+k]=P(q.translate((0,STRAP_Y[pod],0)))
f=[(path-0)]; cable=ribbon(path,[(CABLE/2*np.cos(a),CY+CABLE/2*np.sin(a)) for a in np.linspace(0,2*np.pi,24,endpoint=False)]).translate((0,LINE_Y,0)); world["nape cable"]=cable
soft_=[k for k in world if "shoe" in k or "plate" in k or k in("bridge","nape cable","strap")]
for a in soft_:
    hit=[(k,round((world[a]^q).volume(),2)) for k,q in world.items() if k!=a and (world[a]^q).volume()>.05 and not("cable" in a and "cable" in k) and not("clamp" in k and a=="strap")]
    ok(f"{a} touches nothing it should not",not hit,hit)
t=world["tracker TrackerShell"]
for nm,bb in (("sleeve y<25",box(0,-60+25+LINE_Y,150,200,120,150)),("wedge 25-33",box(0,29+LINE_Y,150,200,8,150)),("tube 33+",box(0,53+LINE_Y,150,200,40,150))): print("  nose to",nm,round(t.min_gap(world["bridge"]^bb,30),1))
for g in (750,1300):
    K=Fit(g); U,q=(K.taut+K.taut.mirror((1,0))+K.under),0
    lid=pods.SHELLS["tracker"]["TrackerShell"]; W=place(K.n,lid,POD_AT,RIDE+STRAP_T,0)
    print("  neck",g,"nose to strap",round(W.min_gap(XZ(grow(U,STRAP_T)-U,-STRAP_BUY/2,STRAP_BUY/2).translate((0,LINE_Y,0)),30),1),"nose to loop",round(W.min_gap(XZ((grow(U,STRAP_T+ROOM+COVER)-U)^CS.square((2*LOOP,900),True),-30,30).translate((0,LINE_Y,0)),30),1))
print("nose to bridge",round(t.min_gap(world["bridge"],20),1),"nose to strap",round(t.min_gap(world["strap"],20),1),"battery lid to bridge",round(world["battery BatteryShell"].min_gap(world["bridge"],20),1))
ok("shoe stays on the plate: plate cannot drop out",(world["tracker shoe"]^place(n,p.translate((0,STRAP_Y["tracker"],1.0)),POD_AT,RIDE+STRAP_T,0)).volume()>50,f'{(world["tracker shoe"]^place(n,p.translate((0,STRAP_Y["tracker"],1.0)),POD_AT,RIDE+STRAP_T,0)).volume():.0f} mm3 in the way after 1 mm')
heads=add(screw(x,y,-STRAP_T-3,CLAMP_SCREW) for x,y in CLAMP)
ok("screw heads pin the shoe",(s^heads.translate((0,2,0))).volume()>5,f"{(s^heads.translate((0,2,0))).volume():.0f} mm3 after 2 mm of slip; heads {min(F.n.gap(POD_AT,q*33.6) for q in(-1,1))+RIDE-3-1.65:.1f} mm or more off the hide")
print("\nFIT ON THE NECK")
for name,g in bal.NECKS.items():
    k=bal.Neck(g); x=np.arange(-36,36.1,.5); old=np.array([k.gap(POD_AT,v) for v in x])-kit.arch_drop(x,spec.ARCH_POD); old-=old.min()
    y=np.arange(WING[0]+1,WING[1]-1,.5); new=np.array([k.gap(POD_AT,v)-F.n.gap(POD_AT,v) for v in y]); new-=new.min()
    rr_=np.linspace(-32,32,65); ro=np.array([float(k.at(v)[3]) for v in (0,20,33)])
    print(f"{name:7s} hard saddle: {np.mean(old<.5):4.0%} of its {x.size/2:.0f} mm lies within 0.5 mm of the hide, ends {old[0]:.1f}/{old[-1]:.1f} mm off | shoe before it squashes: {np.mean(new<.5):4.0%} of {y.size/2:.0f} mm, most {new.max():.1f} mm off")
    K=Fit(g); e0,e1=[np.linalg.norm(np.diff(z.cable(11.5)[2],axis=0),axis=1).sum() for z in(F,K)]
    dt=abs(K.t-F.t); half=np.linalg.norm(np.diff(path,axis=0),axis=1).sum()/2
    print(f"        pods tilt {np.degrees(K.t):.0f} deg; bridge must flex {np.degrees(dt):.0f} deg each side: outer stretch about {dt/34*9:.1%}; flat-printed one {K.t/34*(kit.BRIDGE_H+2):.0%}; cable bend {K.cable(11.5)[0]/CABLE:.1f} D; cable length {e1-e0:+.1f} mm")
print("\narea: old saddle outline",round(kit.PARTS['PodSaddle'][0].project().area()/100,1),"cm2, shoe",round(s.project().area()/100,1),"cm2")
print("lid screws under the shoe but not under the old saddle:")
old=kit.PARTS['PodSaddle'][0].project()
for pod in pods.PODS:
    print(pod,[(round(x),round(y)) for x,y in pods.LID_SCREWS[pod] if not (dot(x,y-STRAP_Y[pod],2)^s.project()).is_empty() and (dot(x,y-STRAP_Y[pod],2)^old).is_empty()],"all covered old",[(round(x),round(y)) for x,y in pods.LID_SCREWS[pod] if not (dot(x,y-STRAP_Y[pod],2)^old).is_empty()])
print("sleeve top over hide at ridge",RIDGE+STRAP_T+ROOM+COVER,"tube top",round(11.5+R_BORE+WALL,1),"was",5+4+kit.SHEET,round(5+4+kit.BRIDGE_H,1))
print("tube wall",WALL,"was",kit.SKIN,"| over the strap",COVER,"was",kit.SHEET)
