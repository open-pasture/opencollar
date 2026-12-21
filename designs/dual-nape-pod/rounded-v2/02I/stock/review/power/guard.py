"""02I charge permission. Functional model only, no hardware access."""
from itertools import product
from pathlib import Path
from math import exp
import csv
root=Path(__file__).resolve().parent
def table(name,rows):
    with (root/(name+'.csv')).open('w') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
def step(state,temp,cold=5,hot=40):
    if temp<=cold:return 'cold'
    if temp>=hot:return 'hot'
    if state=='hot' and temp>hot-5:return state
    if state=='cold' and temp<cold+5:return state
    return 'ok'
# Component corners plus assumed sensor/pack temperature difference.
corners=[]
for c,h,e in product((-1.5,0,1.5),(-1.5,0,1.5),(-2,0,2)):
    lo=10+c-e;hi=38+h-e
    corners.append(dict(cold_error=c,hot_error=h,sensor_minus_cell=e,low=lo,high=hi,cold_restart=lo+5,hot_restart=hi-5))
    assert 0<lo<hi<45
table('trips',corners)
print('Static edges incl +/-2 C sensing offset',min(x['low'] for x in corners),max(x['high'] for x in corners))
# TPS3840PH30 manual reset and active high CE. RMR typical only.
from math import log
logic=[]
for v,r1,r2,r3,r4 in product((3,3.3,3.7,4.4,4.6),(1782,1818),(9900,10100),(4653,4747),(9500,10500)):
    valid=v*(1/r1+1/100000)/(1/r1+1/r2+1/100000)
    unplug=v*r2/(100000+r2)
    idle=(v/r3-10e-6)/(1/r3+1/r4+1/285000)
    trip=v/r1+v/100000
    sink=v/r3+10e-6
    source=v/r4+v/285000+10e-6
    assert valid>.7*v and unplug<.6 and idle>1.4 and trip<.003
    assert max(source,sink)<.002 and .8*v>1.4
    logic.append(dict(V=v,signal_pullup=r1,signal_down=r2,ce_up=r3,ce_down=r4,valid_V=valid,unplugged_V=unplug,undriven_CE_V=idle,trip_sink_mA=1000*trip,CE_source_mA=1000*source,CE_sink_mA=1000*sink,cold_start='wait' if v<3.03 else 'delay then permit if MR high'))
table('static',logic)
print('Static',len(logic),'MR high fraction min',min(x['valid_V']/x['V'] for x in logic),'open max',max(x['unplugged_V'] for x in logic),'CE floating min',min(x['undriven_CE_V'] for x in logic))
# Exhaustive ideal truth table plus known unprotected faults. No credit for NTC backup here.
faults=[]
for t,rail,settled,fault in product((-5,5,10,20,38,40,47),(False,True),(False,True),('normal','card_absent','signal_open','signal_ground','signal_high','CE_ground','detached_sensor','ground_open')):
    temp=22 if fault=='detached_sensor' else t
    ok=step('ok',temp,10,38)=='ok'
    if fault in ('card_absent','signal_open','signal_ground'):ok=False
    if fault=='signal_high':ok=True
    permit=(ok and rail and settled) or fault=='CE_ground'
    if fault=='ground_open':permit=None
    unsafe=permit and not (rail and settled and 10<t<38)
    faults.append(dict(cell=t,rail_good=rail,settled=settled,fault=fault,allow=permit if permit!=None else 'unknown',outside_target=unsafe if permit!=None else 'unknown'))
    if rail and settled and fault in ('normal','card_absent','signal_open','signal_ground'):assert not unsafe
table('faults',faults)
print('Unresolved states',sum(x['allow']=='unknown' for x in faults))
print('Known unsafe logic, excluding unresolved states',sorted(set(x['fault'] for x in faults if x['outside_target']==True)))
# System thermal sensitivity. 1 s steps. 0.5 s sample plus 1.5 s allowance to inhibit.
ramps=[]
for slope,lag,offset in product((.25,1,3,6),(5,30,60,120),(-1.5,0,1.5)):
    for direction in (-1,1):
        cell=sensor=22.
        for sec in range(14400):
            cell+=direction*slope/60
            sensor+=(cell-sensor)*(1-exp(-1/lag))
            if step('ok',sensor+offset)!='ok':break
        end=cell+direction*slope*2/60
        ramps.append(dict(rate_C_min=direction*slope,lag_s=lag,total_offset_C=offset,cut_C=round(end,3),beyond_rating=end<0 or end>45))
table('ramps',ramps)
print('5–40 reference ramps outside rating',sum(r['beyond_rating'] for r in ramps),len(ramps))
# Direct input first, surplus can charge only in window, supplement from cell if short.
# Equivalent power available after conversion, truncation and MPPT effects unmeasured.
def flow(p,l,enabled):
    direct=min(p,l)
    stored=max(0,p-l) if enabled else 0.
    return direct,stored,l-direct
cross=[]
for p,l,enabled in product((0,.01,.1,.633),(.035,.39),(False,True)):
    d,b,s=flow(p,l,enabled)
    assert abs(d+s-l)<1e-10 and d+b<=p+1e-10 and (enabled or b==0)
    cross.append(dict(source_W=p,load_W=l,enable=enabled,direct=d,charge=b,supplement=s))
table('flow',cross)
# Repeat the 02E thermal grid with 02I consumption and panel area.
rows=[]
for a,g,k,r,cap,duty in product((-5,20,30,35,40),(0,500,1000),(.15,.4,.65),(2,5,8),(150,400),(0,.01,.05,1)):
    load=.03674+5*.06*duty/.85
    source=.19*3.7*.9*g/1000
    heat=load+g*.1135*.0665*k
    state=step('ok',a)
    mins=0;direct=stored=draw=0
    for m in range(120):
        t=a+heat*r*(1-exp(-60*(m+.5)/(r*cap)))
        state=step(state,t)
        allow=state=='ok'
        mins+=allow
        d,b,s=flow(source,load,allow)
        direct+=d/60;stored+=b/60;draw+=s/60
    rows.append(dict(ambient=a,irradiance=g,coupling=k,K_W=r,J_K=cap,duty=duty,T120=round(a+heat*r*(1-exp(-7200/(r*cap))),3),charge_window_min=mins,direct_Wh=round(direct,4),charge_Wh=round(stored,4),draw_Wh=round(draw,4),net_Wh=round(stored-draw,4)))
table('solar',rows)
print('5–40 reference 35C sun',next(x for x in rows if list(x.values())[:6]==[35,1000,.4,5,400,0]))
print('Scenarios',list(map(len,[corners,logic,faults,ramps,cross,rows])))
# Energy-only comparison at three cell capacities including controller allowance.
energy=[]
for wh,duty,health in product((8.14,12.025,12.95),(0,.01,.05,1),(1,.7,.5)):
    load=.03074+(.006 if wh>9 else 0)+5*.06*duty/.85
    energy.append(dict(Wh=wh,LED_duty=duty,capacity_factor=health,mW=load*1000,days=round(.8*wh*health/load/24,3)))
table('capacity',energy)
print('Dark days at fresh LED off',[r['days'] for r in energy if r['LED_duty']==0 and r['capacity_factor']==1])
# Explicit acceptance envelope. For monotonic linear ramps a first-order lag
# starting in equilibrium contributes no more than slope * tau.
limits=[]
for rate,lag,offset,direction in product((.25,1,3,6),(5,10,15,30,60,120),(-2,0,2),(-1,1)):
    edge=(40 if direction==1 else 5)-offset+direction*(1.5+rate*(lag+2)/60)
    limits.append(dict(rate=rate,lag=lag,offset=offset,direction=direction,edge_C=round(edge,4),inside=0<edge<45))
table('bounds',limits)
for lag in (5,10,15,30,60,120):
    subset=[s for s in limits if s['lag']==lag]
    print('5–40 reference lag',lag,'minimum cold, maximum hot',min(x['edge_C'] for x in subset),max(x['edge_C'] for x in subset))
# Same PCB, two different strap resistor values. Compare both with common inputs.
compare=[]
for low,high in [(5,40),(10,38)]:
    for lag in (5,10,15,30,60,120):
        for rate,bias,direction in product((.25,1,3,6),(-1.5,0,1.5),(-1,1)):
            cell=reading=22.
            for sec in range(14400):
                cell+=direction*rate/60
                reading+=(cell-reading)*(1-exp(-1/lag))
                if step('ok',reading+bias,low,high)!='ok':break
            end=cell+direction*rate*2/60
            bound=(high if direction==1 else low)+direction*(3.5+rate*(lag+2)/60)
            compare.append(dict(low=low,high=high,lag=lag,rate=rate,direction=direction,offset=bias,trip=round(end,4),outside=end<0 or end>45,bound=round(bound,4)))
    grid=[]
    for row in rows:
        a,g,k,r,cap,duty=list(row.values())[:6]
        load=.03674+5*.06*duty/.85
        source=.19*3.7*.9*g/1000
        heat=load+g*.1135*.0665*k
        state=step('ok',a,low,high)
        mins=0;direct=stored=draw=0
        for m in range(120):
            t=a+heat*r*(1-exp(-60*(m+.5)/(r*cap)))
            state=step(state,t,low,high)
            allow=state=='ok'
            mins+=allow
            d,b,s=flow(source,load,allow)
            direct+=d/60;stored+=b/60;draw+=s/60
        grid.append({**row,'charge_window_min':mins,'direct_Wh':round(direct,4),'charge_Wh':round(stored,4),'draw_Wh':round(draw,4),'net_Wh':round(stored-draw,4)})
    if low==5:assert rows==grid
    else:table('solar_narrow',grid)
    print(low,high,'96 paired misses',sum(x['outside'] for x in compare if x['low']==low and x['lag'] in (5,30,60,120)))
    for maxlag in (10,30):
        subset=[x for x in compare if x['low']==low and x['lag']<=maxlag]
        print('through',maxlag,'s',min(x['bound'] for x in subset),max(x['bound'] for x in subset))
    print('hot sun',next(x for x in grid if list(x.values())[:6]==[35,1000,.4,5,400,0]))
    print('mean charge-enabled min per lit LED-off two-hour scenario',sum(x['charge_window_min'] for x in grid if x['irradiance'] and not x['duty'])/180)
table('options',compare)
# Exercise release hysteresis and classify ramp failures for both resistor selections.
for low,high in [(5,40),(10,38)]:
    status='ok'
    for t,expected in [(low,'cold'),(low+4.9,'cold'),(low+5,'ok'),(high,'hot'),(high-4.9,'hot'),(high-5,'ok')]:
        status=step(status,t,low,high)
        assert status==expected
    print('Failed lags',low,high,sorted({x['lag'] for x in compare if x['low']==low and x['outside']}))
# Equations 4, 6 and 7. Fresh timing capacitor assumed discharged.
timing=[]
for c in (1,2.2,3,4.7,4.8,6.8,8.16):
    for residual in (0,.1,.25,.4,.5,.6,.64,.7):
        d=max(0,log((1-residual)/.36)*350*c)
        timing.append(dict(effective_uF=c,initial_fraction=residual,early_ms=d,meets_1s=d>=1000,margin_vs_510_ms=d-510))
table('delay',timing)
earliest=-log(.36)*350*4.8
print('Cold delay ms min/nom/max',earliest,618.937*6.8+.05,-log(.26)*650*8.16+.05)
assert earliest>1000
startup=[]
for supply,ready,trip in product((3,3.3,3.7,4.4,4.6),(0,5,25,100,500),(10,100,510)):
    exposure=0 if supply<3.03 else max(0,trip-max(ready,earliest))
    startup.append(dict(OUT_V=supply,charger_ready_ms=ready,first_fault_ms=trip,previous_possible_ms=max(0,trip-ready) if supply*10/11.8>=3 else 'uncertain',potential_window_ms=exposure))
table('startup',startup)
print('Fresh start exposures',sum(x['potential_window_ms']>0 for x in startup),'of',len(startup))
uv=[]
for falling,hyst in product((2.955,3,3.045),(.075,.1,.125)):
    state=False
    for mv in [*range(2800,3301,5),*range(3295,2799,-5)]:
        if mv/1000<=falling:state=False
        elif mv/1000>=round(falling+hyst,4):state=True
        uv.append(dict(fall=falling,rise=falling+hyst,mV=mv,rail_eligible_before_delay=state))
    assert not state
table('rail',uv)
print('Quasistatic ramp samples',len(uv))
