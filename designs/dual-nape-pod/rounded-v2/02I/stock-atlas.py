exec(open('stock.py').read())
check=parts
colors.update(base='#a3b4ba',lid='#c2cfd2',panel='#263e5c',metal='#96a5b0')
rust='#a44122'
def begin(n,title,sub):
 start()
 txt(105,65,'OPEN COLLAR     /     PEBBLE 02I     +     POD B                      DIMENSION REVIEW    •    mm                      '+n+'    /    03',46,True,green)
 txt(100,158,title,92,True)
 txt(105,285,sub,46,False,rust)
 line((105,378),(4890,378),'#96aaa9')
def diagram(y,title,objects,labels,down=False,scale=11.8):
 txt(115,y,title,51,True,green)
 cy=y+655
 page.paste(scene(objects,(2200,1160),(0,0,-900 if down else 900),1160/scale),(80,cy-580))
 for i,x,b in labels:tag(1180+scale*x*(-1 if down else 1),cy-scale*b,i)
def legend(y,rows,dy):
 for i,(title,desc,note) in enumerate(rows):
  a=y+i*dy
  tag(2420,a+29,int(title[:2]))
  txt(2500,a,title[3:],53,True)
  txt(2500,a+68,desc,46)
  txt(2500,a+128,note,44,False,rust if note[0]=='!' else green)
  line((2370,a+dy-27),(4880,a+dy-27),'#d3d8d4',3)
def end(n,note):
 line((100,3030),(4890,3030),'#96aaa9')
 txt(105,3080,note,44,True)
 page.save(out / ('map-'+n+'.png'))
def openparts(group):return [(k,a) for k,a in group if k not in ('lid','panel','belt','tape','barrier')]
begin('01','Inside Pod B   /   power, controls and cues','The modeled volumes clear one another. Orange notes identify estimates and unresolved assembly details.')
diagram(430,'A    /    Lid removed    •    module carrier installed',openparts(check),[(1,-31,25),(2,-6,14),(3,-54.5,33),(4,-29,-27),(5,-24,-27),(6,-21,-6)])
diagram(1710,'B    /    Carrier lifted out    •    charger exposed',openparts([(k,a) for k,a in parts if k not in ('head','bay','ear','plug')]),[(7,-38,0),(8,-20,28),(9,15,0),(10,16,24),(11,47,4),(12,64,0)])
legend(435,[
('01 Module allowance    /    40 × 26 × 14','Reserves space for future electronics above the charger.','! No selected board. Lid gap 2.00, shell gap 1.48.'),
('02 Plug allowance    /    10 × 8 × 8','Reserves connector space at the right end of the carrier.','! Mating stroke, cable exit and bend radius remain open.'),
('03 B-only rails    /    four posts on 47 × 11 centers', 'Two separate rails carry the removable gauge. Ø6 tools clear.', '! Adhesive strength and screw retention require testing.'),
('04 Protected 18650    /    USE-18650-3500PCBJST', 'Ø19 × 68.5 maximum. 3.5 Ah typical and 3.25 Ah minimum.', '! Check snap strain, liner squeeze and both end stops.'),
('05 Cell temperature    /    Adafruit 372', 'Reserves 6 × 5 × 4 on the wrapper for the bead and bond.', '! Backup only. The independent 10–38 °C guard is on sheet 3.'),
('06 Harness    /    30 jacket envelopes', 'Solar leads include service loops. Battery leads use a spool.', '! Check folding, strain relief, terminals and pin assignments.'),
('07 Charger    /    Adafruit 4755  •  bq24074','Manages solar input, battery charge and load sharing.','PCB 38.10 × 33.02 verified. Remove carrier for access.'),
('08 Pololu 2123    /    5 V candidate', '11.8 × 16.9 × 2.9 below the carrier. Both PH plugs clear.', '! Verify USB isolation, transients and logic levels.'),
('09 XIAO nRF52840    /    controller and radio','Processes commands and coordinates the cue hardware.','21 × 17.8 outline verified. Check USB access and antenna.'),
('10 DRV2605L    /    Adafruit 2305','Controls the coin motor on the opposite face.','25.8 × 17.8 × 4.6 package verified. Terminals schematic.'),
('11 SparkFun BOB-24474    /    Qwiic Buzzer', 'One 25.4 square board replaces the sounder and audio driver.', '! Validate sound through the closed shell and measure height.'),
('12 Status indicator    /    Adafruit 1612', 'RGB indicator by the right rim. Reserved 10 × 10 × 3.2.', '! Assumes translucent cap. Confirm visibility and supply.')],214)
end('01','Top views   •   +Y points toward the motor. Numbers refer to the inventory at right. No physical assembly has been tested.')
begin('02','Outside Pod B   /   lid, strap and inserts','156 × 92 × 33 shell above the floor   •   35.3 to panel top   •   54.8 from raised pad to panel top in this model')
diagram(430,'C    /    Solar lid    •    outside face',[(k,a) for k,a in check if k in ('base','panel','lid')],[(13,0,0),(14,-65,31),(15,0,-40)])
diagram(1710,'D    /    Animal side    •    X mirrored',check,[(16,0,0),(17,20,32),(18,-61,0),(19,0,34.8),(20,0,-34.8),(21,55,-32)],True,10.6)
legend(445,[
('13 Voltaic P124    /    harvests solar energy', '113.5 × 66.5 × 3.1 upper envelope. Pocket 116 × 69 × 1.2.', '10 pad pitch and enlarged 12 × 20 rear opening modeled.'),
('14 Lid fasteners    /    four axes at X ±65, Y ±31','Secure the cap. A Ø6 driver clears the recess and panel.','! Holes shown. Verify inserts, actual screws and gasket squeeze.'),
('15 Solar cap    /    155 × 91 × 4', 'Seats the panel on a 0.40 layer of 3M 4920 tape.', '! Confirm pad position on the actual panel and solder relief.'),
('16 Passive plate    /    58 × 78 × 5','Clamps the strap against the external plinth.','! No conductive function. Clamping and slip remain untested.'),
('17 Plate screws    /    four axes at X ±20, Y ±32','Transfer clamp load through the external mounting bosses.','! M3 × 12 assumed for a 4 thick compressed strap.'),
('18 Strap    /    50.8 × 4 shown','Carries the pod. A straight segment represents the belt.','! Check wet slip, edge pressure and curvature on a fixture.'),
('19 Motor shoulder    /    vibration transfer', 'Ø10 × 2.7 coin motor behind a 17 × 12 × 3.5 pad and flex carrier.', 'Ø10.6 pocket now gives 0.30 nominal radial allowance.'),
('20 Blind shoulder    /    22 × 14.5 blank', 'The blank ends 1.5 above the vibration pad. Solid floor above.', '! Verify retention and edge pressure on a compliant fixture.'),
('21 Base shell    /    supports and protects the assembly','156 × 92 plan. Floor to seam 29. Shoulders extend 15 below.','! Strap plate and contact projections are additional.')],284)
end('02','Orange notes require resolution before fabrication. The plate and opposite shoulder are passive.')

scene(openparts([(k,a) for k,a in parts if k not in ('head','bay','ear','plug')]),(2700,1600),(220,-470,890),116).save(out/'inside.png')
begin('03','Battery protection   /   two independent sensors','Dimensioned board allowances   •   CE high suspends charging while OUT remains active   •   verification pending')
targets=['guard','interface','sensor','ntc','logic','foot','spool','screw','keeper','clip','saddle','stop','cell','liner','pcb','ph','socket','wire0','wire1']+['wire'+str(i) for i in range(21,30)]
diagram(430,'E    /    Pack and charger    •    cap removed',[(k,a) for k,a in parts if k in targets and (k!='socket' or a.bounding_box()[0]<0)],[(22,-5,-27),(23,44,26),(24,-24,-27),(25,42,-25),(26,12,-27)],scale=12.8)
diagram(1710,'F    /    Inside of cap    •    X mirrored',[(k,a) for k,a in parts if k in ('lid','barrier','panel','tape')],[(27,-16,-27),(28,-40,0),(29,0,40)],True)
legend(445,[
('22 TMP390EVM    /    23 × 18 × 2.8 allowance','Sensor faces the cell through a 0.30 thermal interface.','! Measure detached board. Only 0.90 to lid barrier.'),
('23 TPS3840PH30    /    20 × 16 × 6 allowance','Adafruit 1230 adapter, delay capacitor and insulated mount.','! Check startup, short dips and actual soldered height.'),
('24 Backup NTC    /    Adafruit 372','Separate wrapper contact and THERM input.','! Cannot enforce the pack temperature limits by itself.'),
('25 Lead spool    /    Ø11 post, Ø20 keeper','One and a half turns per lead. Ø6 tool access from above.','! Check jacket OD, minimum radius and vibration wear.'),
('26 Cell support    /    Ø19.6 bore','Two lined clips and two axial stops. Liner allowance 0.30.','! 1.39 spread per clip arm at maximum pack diameter.'),
('27 Thermal barrier    /    68 × 16 × 1','Die-cut insulating sheet including adhesive. Light exterior.','! No heat reduction credited. Check trapped heat and aging.'),
('28 Solar opening    /    12 × 20','Single opening under bonded P124. Cutout in tape is 14 × 22.','! Verify joint sealing, solder height and PV harness folding.'),
('29 Lid and cell remain separate','Lift cap first. Remove spool keeper and free the leads.','! Do not pull the cell out by the sensor or battery leads.')],314)
end('03','Hold powered charging. The two card volumes and wire endpoints are packaging studies. Verify actual pack polarity and board revisions.')
scene(openparts([(k,a) for k,a in parts if k not in ('head','bay','ear','plug','keeper','screw')]),(2700,1600),(0,0,900),106).save(out/'routing.png')
images=[Image.open(out/('map-'+n+'.png')).convert('RGB') for n in ('01','02','03')]
images[0].save(out/'02I.pdf',save_all=True,append_images=images[1:],resolution=300,quality=95)
