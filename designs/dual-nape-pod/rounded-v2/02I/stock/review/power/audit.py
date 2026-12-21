"""02I offline sensitivity exercise, no hardware I/O. Python 3 stdlib."""
import csv
from math import exp, pi, sin
from pathlib import Path
from itertools import product

ROOT = Path(__file__).resolve().parent
def write(name,rows):
    with (ROOT/name).open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

# Charge at measured-cell-equivalent panel hours, treating linear charger
# as transferring current, not converting full maximum-power watts.
wh=3.7*3.5
p_harvest=.19*3.7*.90
def trace(profile,load,usable):
    energy=usable
    for day,psh in enumerate(profile):
        sun=[max(0,sin(pi*(t+.5-360)/720)) if 360<=t<1080 else 0 for t in range(1440)]
        norm=sum(sun)
        for minute,level in enumerate(sun):
            energy=min(usable, energy + level*psh/norm*p_harvest-load/60)
            if energy<=0:
                return round(day+(minute+1)/1440,3),0
    return 'beyond 30',round(energy,3)
rows=[]
for load_mw,fraction in product((5,15,30,60,120),(1,.7)):
    usable=wh*.8*fraction
    load=load_mw/1000
    for name,pattern in {'dark':[0],'dim':[.5],'moderate':[1.5],'clear':[3],'mixed':[3,3,0,0,0]}.items():
        cutoff,end=trace((pattern*30)[:30],load,usable)
        dark=usable/load/24
        if name=='dark' and dark<30: assert abs(cutoff-dark)<.002
        rows.append(dict(battery_side_mW=load_mw,capacity_factor=fraction,
            scenario=name,days_to_reserve=cutoff,remaining_above_reserve_Wh=end,
            dark_days=round(dark,3),neutral_PSH_day=round(load*24/p_harvest,3)))
write('runtime.csv',rows)
# Panel-only effective absorbed heat into a single lump, extra heat from electronics.
# Coupling factor includes reflection, electrical extraction, heat lost to air.
thermal=[]
for ambient, irradiance, fraction, resistance, capacitance in product(
    (-5,20,30,35,40),(0,500,1000),(.15,.4,.65),(2,5,8),(150,400)):
    p=.03+irradiance*.1135*.0665*fraction
    def temp(minute):
        return ambient+p*resistance*(1-exp(-60*minute/resistance/capacitance))
    assert temp(0)==ambient and temp(120)<=ambient+p*resistance+1e-8
    thermal.append(dict(ambient_C=ambient,incident_W_m2=irradiance,coupled=fraction,
        K_W=resistance,J_K=capacitance,heat_W=round(p,4),T30_C=round(temp(30),3),
        T120_C=round(temp(120),3),outside_charge_range=ambient<0 or temp(120)>45))
write('thermal.csv',thermal)

# Temperature thresholds, assuming TS sees just the remote thermistor.
from math import log
def trip(volts, microamps, r25, beta):
    resistance = volts*1e6/microamps
    return 1/(1/298.15+log(resistance/r25)/beta)-273.15
trips=[]
for side,nom,delta in [('cold',2.1,.1),('hot',.3,.03)]:
    for v,i,r,b in [(nom,75,10000,3950),*product((nom-delta,nom+delta),(72,78),(9900,10100),(3910.5,3989.5))]:
        trips.append(dict(edge=side,V=round(v,3),uA=i,R25=r,beta=b,trip_C=round(trip(v,i,r,b),3)))
    ts=[t['trip_C'] for t in trips if t['edge']==side]
    print(side,'min, nominal, max C',min(ts),ts[0],max(ts))
write('ntc.csv',trips)
led=[]
locked=[]
for duty in (0,.01,.05,1):
    load=.036+3.7*.0002+5*.060*duty/.85
    led.append(dict(duty=duty,battery_mW=round(load*1000,3),dark_days=round(.8*wh/load/24,3),
                    neutral_PSH_day=round(24*load/p_harvest,3)))
    print(led[-1])
    for t in thermal:
        ambient=t['ambient_C']
        incident=t['incident_W_m2']
        resistance=t['K_W']
        heat=load+incident*.1135*.0665*t['coupled']
        tau=resistance*t['J_K']
        temps=[ambient+heat*resistance*(1-exp(-60*(m+.5)/tau)) for m in range(120)]
        assert min(temps)>=ambient and max(temps)<=ambient+heat*resistance
        # Illustrative conservative design target, independent of stock charger TS behavior.
        enabled=sum(5<c<40 for c in temps)
        harvest=incident/1000*p_harvest*enabled/60
        locked.append({**{k:t[k] for k in list(t)[:5]},'duty':duty,
            'T120_C':round(ambient+heat*resistance*(1-exp(-7200/tau)),3),
            'in_window_min':enabled,'potential_Wh':round(harvest,4),
            'net_Wh':round(harvest-2*load,4)})
write('led.csv',led)
write('simple_window.csv',locked)
assert (len(rows),len(thermal),len(trips),len(led),len(locked))==(50,270,34,4,1080)
print('Counts runtime thermal NTC LED lockout',len(rows),len(thermal),len(trips),len(led),len(locked))
print('Outside charge limits in reference grid',sum(t['outside_charge_range'] for t in thermal))
for t in locked:
    if t['ambient_C']==35 and t['incident_W_m2']==1000 and t['J_K']==400 and t['K_W']==5 and t['coupled']==.4:
        print(t)
