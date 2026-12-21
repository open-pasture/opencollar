"""Run in 02I. Mechanical reservations only. Uses the original model unchanged."""
from pathlib import Path
exec(Path('bay.py').read_text().split('check=parts')[0])
out=Path('stock')
old=parts
# Preserve mechanical stack and selected assemblies. Identify original owner ranges.
parts=[]
for i,(k,a) in enumerate(old):
 if k in ('metal','coupon','sleeve','tip','cell','seal') or i in range(78,96) or k in ('core','flex','lid','test','base') or i in (118,121) or k.startswith('wire'):continue
 if k=='foil' and abs(a.bounding_box()[0]-18.5)<.01: a=a.translate((-.25,0,0))
 if k=='sleeve':
  x=(a.bounding_box()[0]+a.bounding_box()[3])/2
  a=pin(x,-34.8,datum,3,3.3-datum)-pin(x,-34.8,-10,1.5,14)
 add(k,a)
colors.update(power='#9c467a',buzzer='#ac3c42',socket2='#dfdfd8',light='#45a895',led='#f9ca46',gasket='#152e37',ph='#cfb897',rail='#048f87',terminal='#297bbe',tape='#606068',bond='#78b5b3',lid='#c2d0d7')
# Increase existing opening to enclose both rear pads on P124 drawing.
cap=shells('Pebble')['blank']-box(0,0,31.8,116,69,3)-box(-40,0,28,12,20,6)
add('lid',cap)
add('tape',box(0,0,31.8,111,64,.4)-box(-40,0,31,14,22,2))
# Equal area annular rectangular approximation of compressed gasket
def track(d):return rr(155-2*d,91-2*d,20-d,27.5,1.5)
add('gasket',track(1.71)-track(3.79))
# Separate removable rail set. Flat feet on adhesive, positive screw pilots.
for x in [-54.5,-7.5]:
 rail=box(x,27.5,3.4,6,17,1.6)
 for y in [22,33]:rail+=pin(x,y,4,6,9)-pin(x,y,5,2.1,10)-pin(x,y,9.8,3.2,5)
 add('rail',rail)
 add('bond',box(x,27.5,3,6,17,.4))
for k,a in moving+heads:add(k,a)
# Coin motor core. 0.30 radial margin plus a 0.20 seat allowance.
flex=block(34.8,-15,20,13,12,4)-block(34.8,-16,15,11.9,14)
add('flex',flex)
core=block(34.8,-16,15,11.9,10)-pin(0,34.8,-13.2,10.6,9)
add('core',core)
# Blank alternative seals the negative shoulder for non-test use.
blank=block(-34.8,-15,19.2,12.2,11,3.6)+block(-34.8,-18,22,14.5,3,4)
add('blank',blank)
tip=block(34.8,-19.5,17,12,3.5)
add('tip',tip)
add('motorBond',pin(0,34.8,-13.2,9.8,.2))
add('cell',pin(0,0,-34.25,19,68.5).rotate((0,90,0)).translate((-16,-27,13.5)))
for x,y in lid:
 groove=pin(x,y,28.6,8.6,.4)-pin(x,y,28.55,5,.6)
 base-=groove
 add('faceSeal',groove)
add('base',base)
# Pololu 2123, rounded up, with board tolerance
add('power',box(-20,28,5,11.8,16.9,2.9))
# SparkFun BOB-24474. LS1 sits 2.54 above board center.
bx,by=47,1
buzz=box(bx,by,6,25.4,25.4,1.6)
for dx,dy in product((-10.16,10.16),repeat=2):
 x,y=bx+dx,by+dy
 buzz-=pin(x,y,5,3.302,4)
 add('boss',pin(x,y,3,4.6,3)-pin(x,y,2,2,6))
add('buzzer',buzz)
add('audio',pin(bx,by+2.54,7.6,10,3.4)-pin(bx,by+2.54,10.3,2.8,2))
for s in (-1,1):add('socket2',box(bx+s*10.1,by,7.6,5,8,3.5))
# Top-side logic clearance away from the buzzer
add('chip',box(bx,by-6.5,7.6,8,5,2))
# NeoPixel #1612 envelope under unbroken translucent lid window.
add('light',box(65.6,0,24,10,10,3.2))
add('led',box(65.6,0,27.2,5,5,.6))
# Mated JST-PH allowances beyond simplified headers
for y in [-5.215,6.215]:add('ph',box(-13.006,y,7.1,6,5.8,4.5))
routes=[]
for s,c in [(-1,"#212530"),(1,"#e44439")]:
 # 1.5 turns of vertical-pitch slack on the empty right side.
 r=7.46
 helix=[(float(42+.4*s+r*np.cos(t)),float(-25+r*np.sin(t)),10+11*i/54-1.4*s) for i,t in enumerate(np.linspace(-np.pi/2,2.5*np.pi,55))]
 wire("BAT",c,[(20.05,-27+1.25*s,13),(26,-27+1.25*s,13-1.4*s),(34,-32.46,10-1.4*s),*helix,(26,-15,20-1.4*s),(1+2*s,-13-1.25*s,15-1.5*s),(-2+1*s,-6.215-s,14-1.5*s),(-5.5,-5.215-s,10),(-9.206,-5.215-s,9.5)],.8)
for s,c in [(-1,'#212530'),(1,'#e44439')]:
 wire('SYS',c,[(-9.496,6.215+s,9.5),(-5-s,6.215+s,9.5),(-3-s,12.8-s,9.6-s),(-10-s,16-s,9.6-s),(-18-s,21,8.41)])
 wire('PWR',c,[(-22+s,21,8.41),(-18+s,18+s,11.36),(-6+s,14+s,12.25),(1+s,11+s,12),(7,5+s,7.2)])
 x,y=coords['JP4' if s==1 else 'JP2']
 wire('PV','#ee821e' if s==1 else '#344256',[(x,y,7.36),(x,y,15),(-33-s*2,6,21+s*2),(-10-s*2,5,22+s*2),(-5-s*2,1,22+s*2),(-10-s*2,-6,22+s*2),(-32,-6,24+s*2),(-39,-s*5,27),(-39,-s*5,31.69)])
 wire('ERM','#fb8723' if s==1 else '#1766da',[(6,24+s,10.11),(3,24+s,12),(s,28,12),(s,32,10),(s,34.8,7),(s,34.8,-9.79)])
exec(src[src.index('for j,c in enumerate([\'#162735'):src.index('for j,c in enumerate([\'#e64b43')])
for j,c in enumerate(['#162735','#e64b43','#12bfc0','#f0c130']):
 wire('AUDIO',c,[(19.5+j*1.8,7,7.23),(25+j*1.6,10+j,14),(32+j,4+j*1.1,16),(43+j*2.4,1+j,14),(43.19+j*2.54,-10.43,12),(43.19+j*2.54,-10.43,8.03)],.43)
for j,c in enumerate(['#162735','#e64b43','#12bfc0']):
 wire('STATUS',c,[(18+2*j,-7,7.23),(18+2*j,-7,15),(30,1-1.5*j,20),(50,2-2*j,21),(65.6,3-3*j,23.57)],.43)
# Two bonded saddle concepts leave a curved bedding gap and avoid the lead exits.
colors.update(saddle='#187771',shim='#3c7287',bed='#bc8e6d')
for x in (-39,12):
 saddle=box(x,-27,3.4,9,18,6.6)-pin(0,0,-7,19.6,14).rotate((0,90,0)).translate((x,-27,13.5))
 add('saddle',saddle)
 add('bond',box(x,-27,3,9,18,.4))
# Support areas only, requiring real board underside checks.
for x,y,l,w in [(-38,.5,25,17),(-20,28,8,10),(15,0,13,9),(16,24,16,8)]:
 add('shim',box(x,y,3.4,l,w,1.2))
 for z in (3,4.6):add('bond',box(x,y,z,l,w,.4))
# Mold-in-place feedthrough fill follows the two lead envelopes.
fill=pin(0,34.8,0,5,3)+pin(0,34.8,3,7,1)
for k,a in parts:
 if k in ('wire5','wire9'):fill-=a
add('seal',fill)
# Snap cradles with elastomer bedding and axial bump stops
for x in (-39,12):
 def cylinder(d):return pin(0,0,-4.5,d,9).rotate((0,90,0)).translate((x,-27,13.5))
 clip=(cylinder(21.6)-cylinder(19.6))^box(x,-27,10,10,24,9)
 clip=(clip+box(x,-27,5,9,21.6,8.5))-cylinder(19.6)-box(x,-27,4,10,18,6)
 add('clip',clip)
 add('liner',(cylinder(19.6)-cylinder(19))^box(x,-27,4,10,18,14))
for x in (-51.85,20.6):
 add('stop',box(x,-27,3,2,10,6))
add('ntc',box(-24,-27,23.0,6,5,4))
colors.update(clip='#08786d',stop='#08786d',liner='#ceb183',ntc='#d3843c',faceSeal='#29314e',blank='#9accc9')

for j in (-1,1):
 wire('NTC','#8c4432' if j==1 else '#faac45',[(-27.43,-27+j,25),(-31,-27+j,25),(-46+j,-22+j,24),(-48+j,-14,15),(-48+j,-13.47,7.23)],.43)
# Tall U-shaped support leaves the back of the LED accessible.
ledstand=box(65.6,0,3.4,9,12,20.2)-box(65.6,0,5,10,7.6,19)
add('pedestal',ledstand)
add('bond',box(65.6,0,3,9,12,.4))
for s in (-1,1):add('bond',box(65.6,s*4.4,23.6,9,1.2,.4))
# Detached TI section over cell. Supervisor assembly on +Y side.
colors.update(guard='#b73c54',sensor='#eac95a',interface='#c4dedd',logic='#8c396f',foot='#9fbbc9')
add('interface',box(-5,-27,23,4,2,.3))
add('sensor',box(-5,-27,23.3,2,2,1))
add('guard',box(-5,-27,24.3,23,18,2.8))
add('logic',box(44,26,5,20,16,6))
for x in (37,51):
 add('foot',box(x,26,3.4,5,14,1.2))
 for z in (3,4.6):add('bond',box(x,26,z,5,14,.4))
# Three leads to detached EVM, three to the charge supervisor. Hardwire pad allowances.
for j,c in enumerate(('#ce4529','#485577','#009a85')):
 wire('GUARD',c,[(-15+3*j,-17.6,25),(-22+3*j,-15-j,24-1.4*j),(-40+3*j,-14.5-j,18),(-40+3*j,-13.47,7.2)],.4)
 wire('ENABLE',c,[(-31+2.54*j,-13.47,7.2),(-31+2.54*j,-9-1.6*j,16+1.4*j),(-10,-9-1.6*j,17+1.4*j),(6,6,17+1.4*j),(17,20+2*j,16+1.4*j),(27,24+2*j,14),(33.6,24+2*j,10)],.4)
wire('CE','#cb802d',[(-25.6,-15,7),(-23,-15,21.5),(-9,-14.5,22),(6,6,21.5),(17,27,21),(35,30,17),(56,24,18),(61,23,14),(61,23,9),(54.4,23,9)],.4)
# Bonded spool with removable lid. No penetration through the floor.
post=pin(42,-25,3.4,11,21)-pin(42,-25,15,2.1,10)
keeper=pin(42,-25,24.4,20,1.6)-pin(42,-25,24,2.8,3)
add('spool',post)
add('bond',pin(42,-25,3,11,.4))
add('keeper',keeper)
add('screw',pin(42,-25,26,4.6,1.7)+pin(42,-25,18,2,8))
colors.update(spool='#30766f',keeper='#649c97',screw='#e5e8dd')
# Die-cut insulating patch bonded directly to underside of cap, total includes adhesive.
add('barrier',box(-16,-27,28,68,16,1))
colors.update(barrier='#ded8ba')
print('count'     ,len(parts),len(routes))
hits=[]
for (k,a),(n,b) in combinations(parts,2):
 v=(a^b).volume()
 if v>1e-5:hits.append((k,n,round(v,5)))
print('hits',hits)
if hits:
 def segs(route):
  balls=[M.sphere(route[3]/2,quality=20).translate(q) for q in route[-1]]
  return [(a+b).hull() for a,b in zip(balls,balls[1:])]
 for a,b,v in hits:
  if a.startswith('wire') and b.startswith('wire'): print(a,b,[(i,j) for i,x in enumerate(segs(routes[int(a[4:])])) for j,y in enumerate(segs(routes[int(b[4:])])) if (x^y).volume()>1e-5])
assert not hits
print('pairs',len(parts)*(len(parts)-1)//2)
for role in 'AC':
 print(role,'base conflicts',[(n,round((base^a).volume(),3)) for n,a in cargo(role).items() if (base^a).volume()>1e-5])
for x,y in points:
 assert not any((pin(x,y,17,6,35)^b).volume()>1e-5 for n,b in parts if n not in ('panel','lid','tape','head','barrier'))
for k,a in moving:
 sweep=(a+a.translate((0,0,35))).hull()
 for n,b in parts:
  if n not in ('lid','panel','tape','barrier','head','ear','bay','plug'):assert (sweep^b).volume()<1e-5,(k,n)
print('tool clearance and module lift OK')
for k,a in parts:
 if k in ('bay','power','wire4','wire8','light','ph','rail','buzzer','gasket','motor','terminal','cell','sleeve'):
  print(k,sorted((round(a.min_gap(b,4),3),n) for n,b in parts if b is not a and a.min_gap(b,4)<2.1))
with open(out/'routes.csv','w') as f:
 w=csv.writer(f);w.writerow(['id','bundle','color','OD mm','polyline mm','XYZ mm']);w.writerows(routes)
with open(out/'bounds.csv','w') as f:
 w=csv.writer(f);w.writerow('index part xmin ymin zmin xmax ymax zmax'.split())
 for i,(k,a) in enumerate(parts):w.writerow([i,k,*[round(v,4) for v in a.bounding_box()]])
for name,a in [('base',base),('spool',post),('keeper',keeper),('supervisor-foot-two-required',dict(parts)['foot']),('cell-saddle-two-required',saddle+clip),('cap',cap),('rail-two-required',rail),('motor-core',core),('flex',flex),('blank',blank),('plate',plate),('pad',tip),('carrier-gauge',body+plug+sum([b for k,b in moving[2:]],M())),('stop',dict(parts)['stop']),('led-stand',ledstand),('audio-foot-four-required',dict(parts)['boss'])]:
 path=out/(name+'.stl')
 mesh(a).export(path)
 obj=tm.load(path)
 print(name,obj.is_volume,obj.body_count,obj.area_faces.min())
 assert obj.is_volume and obj.body_count==1 and obj.area_faces.min()>0
