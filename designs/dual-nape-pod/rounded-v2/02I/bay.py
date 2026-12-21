from pathlib import Path
exec(Path('bench.py').read_text().split("exec(src[src.index")[0])
exec(src[src.index('# Dimension sheet'):src.index('start()\nheader')])
X,Y,Z=-31,25,13
L,W,H=40,26,14
colors.update(bay='#e2a641',plug='#a85f2d',ear='#006960',boss='#89b4ae',head='#dce2e2')
body=box(X,Y,Z,L,W,H)
plug=box(X+L/2+5,14,15,10,8,8)
moving=[('bay',body),('plug',plug)]
points=list(product((X-L/2-3.5,X+L/2+3.5),(22,33)))
fixed=[];heads=[]
for x,y in points:
 moving.append(('ear',box(x,y,Z,7,7,2)-pin(x,y,12,2.8,5)))
 fixed.append(('boss',pin(x,y,3,6,10)-pin(x,y,5,2.1,10)))
 heads.append(('head',pin(x,y,15,5,2)+pin(x,y,7,2,8)))
check=parts+moving+fixed+heads
for i,((k,a),(n,b)) in enumerate(combinations(check,2)):
 v=(a^b).volume()
 assert v<1e-5,(k,n,v)
print('assembled',len(check),'solids',i+1,'pairs OK')
for k,a in moving:
 sweep=(a+a.translate((0,0,35))).hull()
 for n,b in parts+fixed:
  if n not in ('lid','panel'):assert (sweep^b).volume()<1e-5,(k,n)
for x,y in points:
 for k,a in parts+moving:
  if k not in ('lid','panel'):assert (pin(x,y,17,6,35)^a).volume()<1e-5,(k,x,y)
print('vertical withdrawal 35 mm and 6 mm tool access OK')
for k,a in moving[:2]:
 print(k,a.bounding_box())
 for n,b in parts:
  gap=a.min_gap(b,4)
  if gap<3:print(n,round(gap,3))
for name,a in [('bay-gauge',body+plug+sum([b for k,b in moving[2:]],M())),('bay-base',base+sum([b for k,b in fixed],M()))]:
 obj=mesh(a)
 print(name,obj.is_watertight,obj.is_volume,obj.body_count)
 assert obj.is_volume and obj.body_count==1
 obj.export(name+'.stl')
start()
txt(108,70,'OPEN COLLAR     /     PEBBLE 02C     +     POD B                                      PACKAGING STUDY    •    mm',46,True,green)
txt(100,170,'Removable module above the charger',98,True)
line((100,330),(4890,330))
view=[(k,a) for k,a in check if k not in ('lid','belt','panel')]
page.paste(scene(view,(3140,2130),(0,-225,900),118),(60,390))
detail=[(k,a.translate((31,-24,-14))) for k,a in moving+fixed+heads]
page.paste(scene(detail,(1670,1420),(250,-390,500),51),(3250,420))
txt(3290,1920,'40 × 26 × 14     /     populated envelope',57,True)
txt(3290,2040,'10 × 8 × 8      /     plug allowance',53,True,'#92471c')
txt(3290,2160,'47 × 11          /     mounting pitch',53,True,green)
txt(3290,2280,'2.0                  /     nominal lid gap',53,True)
line((100,2540),(4890,2540))
txt(105,2650,'Gold block represents reserved volume. The PCB, connector and harness remain unselected.',67,True)
txt(105,2810,'The four mounting ears extend beyond the block. Remove the cap and four screws to lift the gauge vertically.',52)
txt(105,2940,'No electrical connections to the gauge. Existing bench leads remain on passive pads. Verify the charger stack before tooling.',50)
page.save('bay.png')
