from html import escape
from pathlib import Path
import subprocess
ink='#142f40'; mute='#486578'; power='#bf5629'; data='#00796d'; radio='#485baa'; guard='#993c69'
def start(h):
 global s
 s=[f'<svg xmlns="http://www.w3.org/2000/svg" width="1320" height="{h}" viewBox="0 0 1320 {h}"><rect width="100%" height="100%" fill="#f4f7f8"/>']
def txt(x,y,t,size=17,c=ink,b=0,a='start'):
 s.append(f'<text x="{x}" y="{y}" font-family="Liberation Sans" font-size="{size}" font-weight="{700 if b else 400}" fill="{c}" text-anchor="{a}">{escape(t)}</text>')
def line(pts,c,dash=''):
 s.append(f'<polyline points="{pts}" stroke="{c}" stroke-width="3" stroke-linejoin="round" fill="none" stroke-dasharray="{dash or "none"}"/>')
def rect(x,y,w,h,f,c='none'):
 s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{f}" stroke="{c}" stroke-width="1.5"/>')
def box(x,y,w,t,u,c=ink):
 rect(x,y,w,68,'white',c);txt(x+w/2,y+27,t,19,c,1,'middle');txt(x+w/2,y+51,u,15,ink,0,'middle')
def save(n):
 Path(n+'.svg').write_text(''.join(s)+'</svg>')
 for ext in ('pdf','png'):subprocess.run(['rsvg-convert','-f',ext,'-w','2640' if ext=='png' else '1320','-o',n+'.'+ext,n+'.svg'],check=True)
start(1170)
txt(32,44,'OpenCollar   /   Two independent power systems',32,ink,1)
txt(32,76,'02I    •    Functional wiring proposal    /    Each line represents a labeled cable or signal group. See sheet 2 for individual nets.',19,mute)
for x,name,role in [(28,'A','Tracking + local cues'),(692,'B','Local cues + reserved bay')]:
 s.append(f'<g transform="translate({x},100)">')
 rect(0,0,600,970,'#e6edf1')
 txt(20,38,'POD '+name+'     /     '+role,24,ink,1)
 line('104,128 104,178 148,178 148,203',power)
 line('300,128 300,178 215,178 215,203',power)
 line('496,128 496,161 266,161 266,203',guard)
 box(16,60,176,'P124 solar','PV+  /  return',power)
 box(212,60,176,'Protected cell','BAT+  /  BAT−',power)
 box(408,60,176,'372 bead','THERM  /  GND',guard)
 box(16,203,274,'4755  ·  BQ24074','IN    BAT    THERM    CE    OUT',power)
 line('290,237 355,237',guard);txt(322,228,'CE',15,guard,1,'middle')
 box(355,203,229,'TPS3840PH30','OUT + GND   /   CT delay',guard)
 line('470,271 470,320',guard);txt(481,302,'MR',15,guard,1)
 box(355,320,229,'TMP390 · on cell','OUT + GND   /   10–38 °C',guard)
 line('153,271 153,320',power);txt(164,302,'OUT + GND',15,power,1)
 box(16,320,274,'Pololu 4012' if name=='A' else 'Pololu 2123','5 V distribution + local GND',power)
 line('153,388 153,424 300,424 300,458',power)
 if name=='A':line('96,388 96,458',power)
 else:line('224,388 224,407 504,407 504,458',power)
 box(16 if name=='A' else 424,458,160,'1612 LED','AHCT buffer',power)
 line('176,492 223,492' if name=='A' else '377,492 424,492',data);txt(199 if name=='A' else 400,484,'D2',14,data,1,'middle')
 box(223 if name=='A' else 90,458,287,'XIAO nRF52840','5 V in   /   BLE   /   3V3 out',radio)
 line('366,526 366,586 104,586 104,614' if name=='A' else '300,526 300,586 104,586 104,614',data)
 line('300,586 300,614',data)
 if name=='A':line('366,586 496,586 496,614',data)
 txt(10,565,'D4 SDA   +   D5 SCL   +   3V3   +   GND',15,data,1)
 box(16,614,176,'DRV2605L','Motor driver',data)
 box(212,614,176,'Qwiic Buzzer','Sound',data)
 if name=='A':box(408,614,176,'ISM330DHCX','Motion',data)
 line('104,682 104,724',data);txt(115,709,'M+ / M−',14,data,1)
 box(16,724,176,'Coin ERM','Vibration pad',data)
 if name=='A':
  line('491,526 491,546 594,546 594,798 495,798 495,822',radio)
  txt(235,741,'D6 TX → P0.06 RX   /   3.3 V',18,radio,1)
  txt(235,769,'D7 RX ← P0.07 TX   /   3.3 V',18,radio,1)
  box(16,822,568,'nRF9151 Connect Kit    /    nano-SIM','Local 5 V → VBUS 1    •    GND 3    •    UART pins 8 and 7',radio)
  for i,t in [(150,'LTE U.FL → flex'),(450,'GPS U.FL → patch')]:
   line(f'{i},890 {i},917',radio);txt(i,940,t,19,radio,1,'middle')
 else:
  rect(16,822,568,125,'#f8e9df')
  txt(34,855,'B only    /    Shock module allocation',21,'#884121',1)
  txt(34,886,'40 × 26 × 14 mm passive gauge. No module selected.',18)
  txt(34,916,'Power, control and electrode interfaces remain open.',18)
 s.append('</g>')
line('538,592 782,592',radio,'8 6')
rect(619,568,82,46,'#485baa');txt(660,598,'BLE',19,'white',1,'middle')
txt(32,1108,'No electrical connection across the strap. Each pod has its own battery, charger, regulator, I²C bus and ground.',20,ink,1)
txt(32,1142,'Orange  /  power      •      Plum  /  charge protection      •      Teal  /  local cues      •      Blue  /  communications',18,mute)
save('dual')
start(1170)
txt(32,46,'02I   /   Point-to-point connections',31,ink,1)
txt(32,78,'Repeat shared nets once in A and once in B. Matching names apply only inside the same pod.',19,mute)
rows=[
('BOTH','P124 + / −','4755 DC IN / GND','Confirm panel polarity and open-circuit voltage.'),
('BOTH','Protected 1S + / −','4755 BAT / GND','One protected pack per charger. Verify JST order.'),
('BOTH','372 bead, two leads','4755 THERM / GND','Isolate onboard fixed THERM bias per board guide.'),
('BOTH','4755 OUT / GND','Regulator VIN / GND','Also supply TMP390 and PH30 pin 2 / pin 3.'),
('BOTH','TMP390 hot + cold drains','PH30 pin 4  ·  MR','1.8 kΩ up at sensor, 10 kΩ down at supervisor.'),
('BOTH','PH30 pin 5  ·  CT','6.8 µF to GND','100 nF bypass from pin 2 to pin 3. Check delay.'),
('BOTH','PH30 pin 1  ·  RESET','4755 CE','4.7 kΩ up to OUT at charger. High inhibits.'),
('BOTH','Regulator VOUT / GND','XIAO 5V / GND','LED and buffer each take local 5 V and GND.'),
('BOTH','XIAO D4 / D5','DRV and buzzer SDA / SCL','Parallel local bus. Check combined pull-ups.'),
('BOTH','XIAO 3V3 / GND','DRV VIN + buzzer 3V3 / GND','Check peak rail current under simultaneous cues.'),
('BOTH','DRV2605L M+ / M−','Coin ERM + / −','Floating motor pair. Neither wire is ground.'),
('BOTH','XIAO D2 → AHCT1G125 A','Buffer Y → 330 Ω → LED DIN','OE low, 5 V supply, 100 nF bypass. DOUT open.'),
('A','XIAO D4 / D5 + 3V3 / GND','IMU SDA / SCL + VIN / GND','Motion breakout shares A’s local bus.'),
('A','Regulator VOUT / GND','9151 VBUS 1 / GND 3','Kit BAT empty. Disconnect external 5 V for USB.'),
('A','XIAO D6 TX / D7 RX','9151 P0.06 RX / P0.07 TX','Proposed mapping. Verify VDD_GPIO at 3.3 V.'),
('A','Kit LTE / GPS U.FL','LTE flex / GNSS patch','Separate coax. SIM in kit. MAX-M10S kept spare.'),
('A ↔ B','XIAO A radio','XIAO B radio','BLE only. No shared power or signal conductors.'),
('B','Future shock bay','Unconnected','No verified module, harness or electrode interface.')]
for i,(scope,a,b,note) in enumerate(rows):
 y=103+50*i
 rect(26,y,1268,47,'white' if i%2==0 else '#e6edf1')
 for x,t,c in [(40,scope,radio),(143,a,ink),(469,b,ink),(808,note,mute)]:txt(x,y+30,t,18,c,x==40)
txt(32,1047,'Engineering hold    /    Verify charge timing, sensor lag, USB backfeed, LTE current peaks and cue rail headroom.',20,guard,1)
txt(32,1087,'This electrical proposal adds the second cue stack and status buffers. Terminal locations and currents require bench verification.',18)
txt(32,1123,'No powered approval. Wire lengths, connector access, new A packaging and RF performance still need validation.',18)
save('nets')
subprocess.run(['pdfunite','dual.pdf','nets.pdf','Wiring.pdf'],check=True)
