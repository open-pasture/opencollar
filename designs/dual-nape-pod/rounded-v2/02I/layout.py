import sys
sys.path.insert(0,"..")
from camera import *
import model
colors.update(base='#586a7a',plate='#26394b',belt='#ad8159',flex='#138f85',tip='#71d5bc',blank='#b6c1ce',core='#1d555c',motor='#ed9626',cell='#668bb9',bolt='#d4d6d5')
def block(y,z,w,d,h,r=3):return rr(w,d,r,z,h).translate((0,y,0))
for t in (3,4):
 model.T=t
 p=shells('Pebble')
 base,plate=p['base'],p['plate']
 parts=[]
 for s in [-1,1]:
  y=34.8*s
  base-=block(y,-9,25,17,9,4)
  base+=block(y,-15,24,16,17,5)-block(y,-16,20,13,17,4)
  plate-=block(y,-23,25.6,17.6,15,5)
  if s<0:continue
  parts.extend([('flex',block(y,-15,20,13,12,4)-block(y,-16,15,11,14)),('motor',pin(0,y,-13,10,2.7)),('core',block(y,-16,15,11,10)-pin(0,y,-13,10,8)),('tip',block(y,-18,17,12,2))])
 y=-34.8
 # Nominal catalog length only. The seating datum and diameter need measurement.
 length=25.4*3/8
 datum=-19.45+length
 pitch=9.3
 gauge_d=6.35
 bore=8
 coupon=block(y,-15,19.2,12.2,11,3.6)+block(y,-18,22,14.5,3,4)
 refs=[]
 for x in [-pitch/2,pitch/2]:
  coupon-=pin(x,y,-20,bore,20+datum)
  refs.append(('metal',pin(x,y,datum-length,gauge_d,length)))
 fixed=[('base',base),('plate',plate),('cell',cargo('B')['cell']),('solar',p['solar'])]
 for x,b in mount:
  fixed.append(('bolt',pin(x,b,-12.65-t,5.7,1.65)-M.cylinder(1,1.2,quality=6).translate((x,b,-13-t))))
  fixed.append(('shaft',pin(x,b,-11-t,3,12 if t==4 else 10)))
 for w in (44.45,50.8):
  items=fixed+parts+[('coupon',coupon),('belt',box(0,0,-8-t,202,w,t))]+refs
  test=items+[('tool',pin(x,b,-38,6,25.35-t)) for x,b in mount]
  hits=[(k,l,v) for (k,a),(l,b) in combinations(test,2) if (v:=(a^b).volume())>.00001]
  print('stack',w,t,'hits',hits)
  assert not hits
  # Conservative swept silhouette of stepped insert for straight withdrawal
  sweep=block(y,-45,19.2,12.2,41,3.6)+block(y,-45,22,14.5,30,4)
  assert all((sweep^s).volume()<1e-5 for k,s in test if k not in ('coupon','metal'))
import csv,xml.etree.ElementTree as ET
colors.update(base='#607385',coupon='#19857e',metal='#8b949b',cell='#5585ac',pcb='#086954',xiao='#293e54',drv='#4a5fa0',chip='#142834',foil='#b8c6c7',socket='#f4eada',pad='#e0ad52',reg='#885477',audio='#2b3842',seal='#2c9281',belt='#b38a66',panel='#243952')
base-=pin(0,34.8,-1,5,6)
parts=[(k,a) for k,a in items if k not in ['base','solar']]
def add(k,s):parts.append((k,s))
add('base',base)
add('lid',p['solar']);add('panel',cargo('B')['panel'])
seal=pin(0,34.8,0,5,3)+pin(0,34.8,3,7,1)
for x in [-1,1]:seal-=pin(x,34.8,-1,1.35,6)
add('seal',seal)
coords={e.get('name'):(float(e.get('x'))-57.05,float(e.get('y'))-16.01) for e in ET.parse('anchors.xml').iter('element')}
for k,x,y,l,w in [('pcb',-38,.5,38.1,33.02),('xiao',15,0,21,17.8),('drv',16,24,25.8,17.8),('reg',-5,6,12,14)]:
 add(k,block(y,5,l,w,1.6,1.6).translate((x,0,0)))
 if k=='pcb':
  for key,dx,dy,L,W,h,col in [('BATT',2,0,9,6,5,'socket'),('SYSOUT',2,0,9,6,5,'socket'),('X2',0,0,8,9,3.5,'foil'),('X3',2.6,0,15.25,9,11,'chip')]:
   a,b=coords[key];add(col,box(a+dx,b+dy,6.6,L,W,h))
  for key in ['JP2','JP4']:
   a,b=coords[key];add('pad',pin(a,b,6.6,2,.25))
  add('chip',box(-34,-2,6.6,6,6,2))
  for i in range(11):add('pad',pin(-50.7+i*2.54,-13.47,6.6,1.8,.2))
  for a,b in product((-1,1),repeat=2):add('pad',pin(x+a*16.51,y+b*13.97,6.6,3.4,.2)-pin(x+a*16.51,y+b*13.97,6.5,2.5,1))
 else:
  add('chip',box(x,y,6.6,6,6,2.7))
  for i in range(-3,4):
   for b in [-1,1]:add('pad',pin(x+i*(1.4 if k=='reg' else 2.54),y+b*(w/2-1.4),6.6,1.25,.2))
  if k=='xiao':add('foil',box(23,0,6.6,6,8,3))
  if k=='drv':
   for a in (-1,1):add('socket',box(x+a*10,24,6.6,5,6,3))
add('audio',pin(47,-4,5,30,11)-pin(47,-4,14,5,3))
add('reg',box(45,20,5,16,10,4))
add('foil',pin(0,0,18.5,12,1).rotate((0,90,0)).translate((0,-27,13.5)))
routes=[]
def wire(name,color,pts,r=.51):
 key='wire'+str(len(routes));colors[key]=color
 balls=[M.sphere(r,quality=20).translate(q) for q in pts]
 add(key,M.batch_boolean([(a+b).hull() for a,b in zip(balls,balls[1:])],m.OpType.Add))
 routes.append((key,name,color,2*r,round(np.linalg.norm(np.diff(pts,axis=0),axis=1).sum(),2),pts))
for s,c in [(-1,'#212530'),(1,'#e44439')]:
 wire('BAT',c,[(20.01,-27+s,13),(22,-27+s,13),(25-s,-24,13),(25-s,-19,11),(21-s,-15-s,10),(15,-13-s,9.5),(-9,-13-s,9.5),(-14,-5.215-s,9.5),(-15.496,-5.215-s,9.5)])
 wire('SYS',c,[(-15.496,6.215+s,9.5),(-13,6.215+s,10),(-10,6.215+s,9),(-9,6.215+s,7.2)])
 wire('PWR',c,[(-1,5+s,7.2),(2,5+s,10),(6,5+s,8),(7,5+s,7.2)])
 x,y=coords['JP4' if s==1 else 'JP2']
 wire('PV','#ee821e' if s==1 else '#344256',[(x,y,7.36),(x,y,15),(x-1,y-1,20),(-41-s*2,0,23),(-41-s*2,-4,27),(-41-s*2,-4,31.69)])
 wire('ERM','#fb8723' if s==1 else '#1766da',[(6,24+s,10.11),(3,24+s,12),(s,28,12),(s,32,10),(s,34.8,7),(s,34.8,-9.79)])
 wire('BUZ','#d94678' if s==1 else '#282845',[(45+s,17,9.51),(45+s,14,13),(45+s,11,18),(45+s,7,18),(45+s,6,16.51)])
for j,c in enumerate(['#162735','#e64b43','#12bfc0','#f0c130']):
 x=11+j*2.54
 wire('I2C',c,[(x,7.5,7.23),(x,10,10),(x,14,10),(x,16.5,7.23)],.43)
for j,c in enumerate(['#e64b43','#212530','#2dbec6']):
 wire('AUDIO',c,[(20+j*2.4,7,7.23),(26+j*2.4,10,11),(31+j*2.4,16,11),(38,22-j*2.2,9.43)],.43)
with open('routes.csv','w') as f:
 w=csv.writer(f);w.writerow(['id','bundle','color','assumed OD mm','polyline mm','XYZ mm']);w.writerows(routes)
for (k,a),(n,b) in combinations(parts,2):
 v=(a^b).volume()
 assert v<.00001,(k,n,v)
print(len(parts),'solids',len(routes),'conductors',len(parts)*(len(parts)-1)//2,'pairs clear above 0.00001 mm3')
with open('bounds.csv','w') as f:
 w=csv.writer(f);w.writerow('index part xmin ymin zmin xmax ymax zmax'.split())
 for i,(k,a) in enumerate(parts):w.writerow([i,k,*[round(v,4) for v in a.bounding_box()]])
# Dimension sheet in true orthographic projection at 20 pixels per mm.
ink='#193646';green='#006c66';white='#f6f5f0'
def start():
 global page,d
 page=Image.new('RGB',(5000,3200),white);d=ImageDraw.Draw(page)
def txt(x,y,v,n=46,b=False,c=ink,anchor='lt'):
 d.text((x,y),v,font=ImageFont.truetype('/usr/share/fonts/liberation/LiberationSans-'+('Bold' if b else 'Regular')+'.ttf',n),fill=c,anchor=anchor)
def line(a,b,col=ink,width=4):d.line([a,b],fill=col,width=width)
def dim(x,y,X,Y,t):
 line((x,y),(X,Y))
 for i,j in [(x,y),(X,Y)]:line((i-13,j+13),(i+13,j-13))
 cx=(x+X)/2;cy=(y+Y)/2
 d.rounded_rectangle((cx-80,cy-34,cx+80,cy+34),10,fill=white)
 txt(cx,cy,t,46,True,ink,'mm')
def tag(x,y,s):
 d.ellipse((x-40,y-40,x+40,y+40),fill=ink,outline=white,width=4)
 txt(x,y,str(s),45,True,'white','mm')
def header(n,title):
 txt(105,75,'OPEN COLLAR     /     PEBBLE 02C     •     POD B                                    '+n+'    /    02       +       ALL DIMENSIONS IN mm',47,True,green)
 txt(100,178,title,102,True)
 line((105,345),(4890,345),'#a7b5b6')
start()
header('01','Open pod    /    Power, control and cue wiring')
openpod=[(k,a) for k,a in parts if k not in ('lid','panel','belt')]
page.paste(scene(openpod,(3360,2040),(0,0,900),102),(100,495))
for z,col,thickness in [(28,'#425766',4),(10,'#304757',6)]:
 for poly in base.slice(z).to_polygons():
  pts=[(1780+20*x,1515-20*y) for x,y in poly]
  d.line(pts+[pts[0]],fill=col,width=thickness)
for x,y in lid:
 d.ellipse((1780+x*20-39,1515-y*20-39,1780+x*20+39,1515-y*20+39),fill='#364d5a')
d.rectangle((1780-910,1515-80,1780-730,1515+240),outline='#ffcd72',width=5)
dim(220,451,3340,451,'156')
dim(115,595,115,2435,'92')
for i,(x,y) in enumerate([(-16,-27),(-34,-2),(-5,0),(15,0),(16,24),(45,20),(47,-4),(-50,-2),(-6,34.8)],1):
 tag(1780+x*20,1515-y*20,i)
txt(3550,435,'Component envelopes',65,True)
for i,(name,size) in enumerate([('Protected 18650','Ø18.4 × 69   •   conservative'),('bq24074 charger','38.10 × 33.02 PCB'),('Power conditioning','12 × 14   •   reserved'),('XIAO nRF52840','21 × 17.8 PCB'),('DRV2605L driver','25.8 × 17.8 × 4.6'),('Audio interface','16 × 10 × 4   •   reserved'),('Sounder','Ø30 × 11   •   estimated'),('P124 lid entry','9 × 16 slot   •   lid removed'),('Motor feedthrough','Ø5 bore   /   Ø7 flange')],1):
 y=580+(i-1)*209
 tag(3590,y+35,i);txt(3680,y,name,53,True);txt(3680,y+80,size,46)
txt(3550,2500,'Origin at floor center.  +Y is up.',47,True,green)
line((105,2650),(4890,2650),'#a7b5b6')
for j,(label,keys) in enumerate([('Battery / regulated feed',['pos','neg']),('Panel',['wire9','wire3']),('I²C + power',['wire12','wire13','wire14','wire15']),('Motor',['wire4','wire10']),('Audio',['wire16','wire17','wire18','wire5'])]):
 x=[110,1440,2150,3140,3950][j]
 for h,key in enumerate(keys):line((x+h*66,2780),(x+h*66+52,2780),colors.get(key,{'pos':'#e44439','neg':'#212530'}.get(key)),22)
 txt(x+len(keys)*66+18,2755,label,48,True)
txt(110,2910,'Routing study only. Board details and terminations are schematic. The electrode gauge is unpowered and has no driver or wiring.',53,True)
txt(110,3030,'Red and black identify supply pairs. The panel leads end at the removed lid. Connector bodies, strain relief and wire slack need physical verification.',49)
page.save('01-plan.png')
start()
header('02','Inside the housing    /    Vertical clearances')
def view(items,center,size,eye,span,pos):
 page.paste(scene([(k,a.translate(tuple(-v for v in center))) for k,a in items],size,eye,span),pos)
view(openpod,(0,0,5),(2740,1680),(230,-640,810),133,(35,400))
def section(y,depth):
 out=[]
 for k,a in parts:
  c=a^box(0,y,-30,170,depth,75)
  if not c.is_empty():out.append((k,c))
 return out
view(section(34.8,1),(0,34.8,-6),(950,1340),(0,-800,0),42,(2830,575))
view(section(-34.8,1),(0,-34.8,2),(950,1340),(0,-800,0),52,(3900,575))
txt(2850,425,'Motor side',65,True);txt(3920,425,'Battery side',65,True)
txt(2860,1905,'Ø10 × 2.7 motor',48,True)
txt(3920,1905,'Blind gauge only',48,True)
txt(110,2025,'Cap removed    /    4 mm belt stack',56,True)
line((105,2170),(4890,2170),'#a7b5b6')
for j,(title,lines) in enumerate([('Housing and cap',['Body   156 × 92 × 33','Floor   Z 0 to 3    /    seam   Z 29','Panel   113.5 × 66.5 × 3.1 envelope','Panel top   Z 35.3 including bond']),('Clamp and inserts',['Plate   58 × 78 × 5    /    Z −17 to −12','Belt   50.8 × 4    /    Z −12 to −8','Clamp pattern   40 × 64    /    M3','Insets   X 0    /    Y ±34.8']),('Routing limits',['Pad face   Z −18    /    gauge   Z −19.45','Board undersides   Z 5    /    floor   Z 3','P124 entry   X −41    /    Y −4','Lid screws   X ±65    /    Y ±31'])]):
 x=110+1640*j;txt(x,2270,title,61,True,green)
 for r,l in enumerate(lines):txt(x,2415+r*114,l,50)
txt(110,2960,'Blue cylinder = cell. Silver cylinders = provisional fit volumes. The sections cut through the two inset centers and omit out-of-plane wires.',48,True)
txt(110,3070,'No electrical output module, electrode termination, enclosure seal or audio outlet is qualified. Clearances apply only to the solids shown.',48)
page.save('02-section.png')
