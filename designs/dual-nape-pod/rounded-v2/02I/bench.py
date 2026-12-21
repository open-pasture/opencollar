from pathlib import Path
# Reuse 02C construction and separate all revised outputs.
src=Path('layout.py').read_text()
exec(src.split("with open('routes.csv'")[0])
parts=[(k,a) for k,a in parts if k not in ('coupon','base')]
colors.update(sleeve='#764aaa',test='#145768',metal='#879bab')
add('test',box(36,-31,5,13,12,1.6))
for i,(x,c) in enumerate([(-4.65,'#ee9620'),(4.65,'#14cdda')]):
 y=-34.8
 coupon-=pin(x,y,-10,3.2,8)
 add('sleeve',pin(x,y,datum,2.8,3.3-datum)-pin(x,y,-10,1.5,14))
 Y=-38.7+1.8*i
 end=-33+4*i
 add('pad',pin(34,end,6.6,2.8,.4))
 wire('PASSIVE-'+str(i+1),c,[(x,y,datum+.45),(x,y,3.85),(x,y-1,5.1),(x,Y,5.8),(25-3*i,Y,5.8),(30-3*i,end,8.5),(33,end,8.5),(34,end,7.45)],.45)
add('coupon',coupon);add('base',base)
exec(src[src.index("with open('routes.csv'"):src.index('start()\nheader')].replace("'routes.csv'","'bench-routes.csv'").replace("'bounds.csv'","'bench-bounds.csv'"))
start()
txt(100,70,'OPEN COLLAR    /    PEBBLE 02C      +      PASSIVE BENCH FIXTURE                                     ALL DIMENSIONS IN mm',48,True,green)
txt(100,165,'Two insulated passages to isolated test pads',99,True)
line((105,320),(4890,320),'#a7b5b6')
view=[(k,a) for k,a in parts if k not in ('lid','panel','belt')]
page.paste(scene(view,(3080,2030),(0,95,900),109),(50,400))
cut=box(0,-29.8,-25,26,10,56)
detail=[(k,(a^cut).translate((0,34.8,7))) for k,a in parts if k in ('coupon','base','metal','sleeve','wire19','wire20','cell') and (a^cut).volume()>0]
page.paste(scene(detail,(1700,1620),(0,-900,0),33),(3200,490))
txt(3240,370,'Section through contact axes',61,True)
txt(3250,2150,'Violet sleeves    /    Ø2.8 OD, Ø1.5 ID',48,True)
txt(3250,2240,'Ø3.2 passages   •   9.30 centers   •   Ø0.90 leads',44)
txt(120,2470,'Lead exit detail    /    cell and shell hidden',56,True)
detail=[(k,a.translate((-15,34.8,5))) for k,a in parts if k in ('test','wire19','wire20','metal','sleeve') or (k=='pad' and a.bounding_box()[0]>30)]
page.paste(scene(detail,(2000,570),(0,-900,205),32),(50,2570))
txt(2150,2500,'Amber and cyan terminate on separate floating pads.',64,True,green)
for i,l in enumerate(['No output stage, power connection or PCB traces.','Contact cylinders and test pads represent envelopes only.','No seal, strain relief or retention is qualified.','For fixture review only. Do not fit to livestock.']):
 txt(2150,2650+110*i,l,50)
page.save('bench.png')
