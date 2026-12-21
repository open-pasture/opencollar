"""DC demand sensitivity. No transient response or battery protection assumed."""
from itertools import product
import csv
from pathlib import Path
rows=[]
for role in 'AB':
 for mode in ('concurrent','separate'):
  start=len(rows)
  for radio,motor,audio,led,v,eff in product((150,350,600) if role=='A' else (0,), (60,100,150),(45,95),(0,60),(3,3.7,4.2),(.8,.9)):
   # 40 mA allowance for controller and sensors. Linear local regulator.
   cue=motor+audio
   total=40+led+(radio+cue if mode=='concurrent' else max(radio,cue))
   rows.append(dict(pod=role,mode=mode,tracker_mA=radio,motor_mA=motor,audio_mA=audio,LED_mA=led,V=v,efficiency=eff,local_3V3_mA=40+cue,total_5V_mA=total,input_mA=round(total*5/v/eff),above_500=total>500))
  subset=rows[start:]
  print(role,mode,len(subset),'above 500mA',sum(r['above_500'] for r in subset),'peak 5V',max(r['total_5V_mA'] for r in subset),'peak input',max(r['input_mA'] for r in subset))
with open(Path(__file__).with_suffix('.csv'),'w') as f:
 w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
