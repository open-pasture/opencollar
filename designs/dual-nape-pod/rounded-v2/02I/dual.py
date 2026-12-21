exec(open('stock.py').read().split("with open(out/'routes.csv'")[0])
import sys
colors.update(bridge='#22867b',IMU='#713fa1',LTE='#223847',buffer='#ed8836',shield='#bac9d4',contact='#d2ab64',mount='#648c93')
add('buffer',box(30,-6,4,7,6,4))
add('mount',box(30,-6,3,7,6,1))
B=parts[:]
parts=[(k,a) for k,a in B if k not in ('bay','ear','plug')]
parts=[(k,box(-21,29,5,15.4,15.4,5.7) if k=="power" else a) for k,a in parts]
for i in (2,3,6,7):
 a=routes[i];pt=a[-1].copy();j=-1 if i in (2,6) else 0
 pt[j]=(pt[j][0],20.79,9.5)
 parts=[p for p in parts if p[0]!=a[0]];old=routes[i+1:];routes=routes[:i];wire(a[1],a[2],pt,.51);routes+=old
bridge=box(-31,26,13,56.4,22,4.5)
for x,y in points:bridge-=pin(x,y,12,2.8,6)+pin(x,y,15,5.8,4)
add('bridge',bridge)
add('mount',box(-31,26,17.5,41,14,.5))
add('kit',box(-31,26,18,55.88,20.32,1.6))
add('shield',box(-32,26,19.6,33,15,6.4))
for x in [-55,-9]:add('contact',box(x,26,19.6,7,13,5.9))
add('IMU',box(11.5,25,23,17.8,25.4,4))
add('patch',box(39,5,21.4,35,35,7))
add('LTE',box(-3,-11,27.4,45,12,1))
add('mount',box(39,5,28.4,32,32,.6))
add('mount',box(-3,-11,28.4,40,10,.6))
add('mount',box(11.5,25,27,14,20,2))
for i in range(3):
 a=routes[18+i];pt=a[-1]
 pt[-2]=(53,2-2*i,20)
 pt.insert(-1,(59,2-2*i,20))
 routes.pop(18+i);parts=[p for p in parts if p[0]!=a[0]]
 old=routes[18+i:];routes=routes[:18+i];wire('STATUS',a[2],pt,.43);routes+=old
wire('GNSS','#765536',[(-3,29,24),(1,29,25),(1,10,26),(12,9,26),(20.9,9,26)],.6)
wire('LTE','#433e39',[(-3,20,24),(-1,16,26),(0,9,27),(0,-4.4,28)],.6)
wire("UART pair","#446bdb",[(-2,18,21),(2,10,24),(14,6,23),(14,3,10.5)],.75)
wire("5V pair","#b2472b",[(-19,29,11.5),(-19,38,11.5),(-19,38,18),(-19,37.5,19)],.8)
wire("IMU bus","#0b9785",[(19,18,11),(20,16,15),(19,16,22)],1)
def checkset(name,group):
 hits=[]
 for i,((k,a),(n,b)) in enumerate(combinations(group,2)):
  v=(a^b).volume()
  if v>1e-5:hits.append((k,n,round(v,4)))
 print(name,len(group),i+1,hits)
 return hits
bad=checkset('B',B)+checkset('A',parts)
if bad:sys.exit(1)
mesh(bridge).export(out/'tracker-bridge.stl')
obj=tm.load(out/'tracker-bridge.stl')
assert obj.is_volume and obj.body_count==1 and obj.area_faces.min()>0
for role,group in [('A',parts),('B',B)]:
 with open(out/(role+'-bounds.csv'),'w') as f:
  w=csv.writer(f);w.writerow('index part xmin ymin zmin xmax ymax zmax'.split())
  for i,(k,a) in enumerate(group):w.writerow([i,k,*a.bounding_box()])
 for k,a in group:
  if k in ['power','kit','patch','IMU','LTE','buffer','bridge','shield']:
   print(role,k,'nearest',sorted((round(a.min_gap(b,6),3),n) for n,b in group if a is not b)[:5])
with open(out/'A-routes.csv','w') as f:
 w=csv.writer(f);w.writerow('id bundle color diameter length path'.split());w.writerows(routes)
for k,g in [('patch',35),('LTE',45)]:
 a=dict(parts)[k];xy=a.bounding_box()
 overlap=(a^box(0,0,0,113.5,66.5,40)).volume()/a.volume()
 print('panel projected overlap',k,overlap)
for role,group in [('A',parts),('B',B)]:
 for view,eye in [('top',(0,0,900)),('open',(220,-470,890))]:
  scene([(k,a) for k,a in group if not (k=='mount' and a.bounding_box()[2]>26) and k not in ('lid','panel','belt','tape','barrier')],(2550,1500),eye,132).save(out/(role+'-'+view+'.png'))
