"""The bridge's gap over the ridge and the wire's pocket, on the three necks."""
import here
import soft as soft2; from soft import *
import study
from scipy.optimize import brentq
OK=[]
def ok(n,g,d=""): OK.append(g); print(("PASS " if g else "FAIL ")+n+"  "+str(d))
print("GAP OVER THE RIDGE: the bridge flexes flat to each neck, strap pulled straight across the channel (worst case)")
w=CHANNEL[0]/2
for name,g in bal.NECKS.items():
    n=bal.Neck(g); x,z,_,_=(float(v) for v in n.at(w)); r=n.a**2/n.b
    rise=n.b-z                                                   # how far the ridge stands above the pads' inner edges
    e=np.array([float(v) for v in n.at(w,CHANNEL[1])[:2]])
    clear=e[1]-n.b                                               # straight chord between the channel's two top corners
    ok(f"{name}: ridge radius {r:.0f} mm, room left over the ridge before the pads squash",clear>0.5,f"{clear:.1f} mm")
print("\nWIRE: bridge middle neck shape; each neck with the pods where the strap holds them")
b,(r,h,path,sec)=bridge(); sway=lane(path)
def straplen(K,at):
    x,z,t,_=(float(v) for v in K.n.at(at,RIDE+STRAP_T)); c,k=np.cos(np.radians(t)),np.sin(np.radians(t))
    a=np.array([x-38*c-2*k,z+38*k-2*c]); q=np.array([K.n.at(v,RIDGE+STRAP_T/2)[:2] for v in np.linspace(-45,45,361)])
    hull=max(CS.hull_points(np.r_[q,[a,a*[-1,1]]]).to_polygons(),key=len); top=np.array(sorted([p for p in hull if p[1]>=a[1]-1e-6],key=lambda p:p[0]))
    return np.linalg.norm(np.diff(top,axis=0),axis=1).sum()
base=straplen(F,POD_AT); L={}
for name,g in bal.NECKS.items():
    K=Fit(g); at=brentq(lambda a:straplen(K,a)-base,60,95); soft2.POD_AT=at; p=Fit(g).cable(HEIGHT_C)[2]; soft2.POD_AT=POD_AT
    L[name]=np.linalg.norm(np.diff(p,axis=0),axis=1).sum()
print("  shortest wire, boot to boot:",{k:round(v,1) for k,v in L.items()})
def swung(A):
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]; return np.c_[path[:,0],CY-A*np.sin(np.pi*s/s[-1])**2,path[:,1]]
length=lambda q:np.linalg.norm(np.diff(q,axis=0),axis=1).sum()
def bend(q):
    g=np.gradient(q,axis=0);gg=np.gradient(g,axis=0); return (np.linalg.norm(g,axis=1)**3/np.linalg.norm(np.cross(g,gg),axis=1))[3:-3].min()
hold=length(swung(SWAY))-length(swung(0))
print(f"  pocket takes {hold:.1f} mm of spare wire")
for a,c in (("small","middle"),("middle","large")): ok(f"wire tied for the {a} neck: pocket takes the spare on the {c} neck",hold>=L[a]-L[c],f"{L[a]-L[c]:.1f} mm")
print(f"  one length for all three would need {L['small']-L['large']:.1f} mm")
for A in (0,SWAY/2,SWAY):
    q=swung(A); tube=add((M.sphere(CABLE/2,20).translate(tuple(u))+M.sphere(CABLE/2,20).translate(tuple(v))).hull() for u,v in zip(q[2:-2],q[3:-2]))
    ok(f"wire swung {A:.0f} mm: clear of the bridge, bend 4 x its diameter or more",(tube^b).volume()<1 and bend(q)/CABLE>=4,f"{(tube^b).volume():.2f} mm3, bend {bend(q)/CABLE:.1f}")
wall=min((ribbon(path,lambda i:wide(R_BORE,sway[i]))).min_gap(ex(CS.square((60,60),True),-1,1).translate((0,0,-500)),1),9)
print("  wall between pocket and strap at the ridge",round(CY-SWAY-R_BORE-SLOT_Y,2),"mm")
print("ALL PASS" if all(OK) else "SOMETHING FAILED")
