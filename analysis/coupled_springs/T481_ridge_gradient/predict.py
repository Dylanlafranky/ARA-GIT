"""Forecast whole x before any new 3D release is scored."""
from model import *
from argparse import ArgumentParser
from functools import lru_cache
import json,time

@lru_cache(None)
def history(which,n):
    data=read(OLD/(which+'_centres.csv'))
    return [np.mean([float(r['B_spring']) for r in data if int(float(r['turns']))==n
                     and int(float(r['load']))==k]) for k in (0,5,15,50)]

def interpolate(n,load,width):
    start,finish=[np.interp(load,[0,.05,.15,.5],history(which,n)) for which in ('primary','smooth')]
    return start+(finish-start)*(width-10)/20

@lru_cache(None)
def simple(n,load,per_turn):
    b=chain(n,load,per_turn)
    values={}
    for w in WIDTHS:
        init=Initial(b,w/100)
        pulse=Release(init,4096)
        assert pulse.error<1e-6
        event=pulse.trade(n//2)
        values[w]=2*event[0][2].sum() if event else None
    return values

def inputs(out):
    return [ROOT/'T481_PROTOCOL_v1.md',ROOT/'model.py',ROOT/'predict.py',SPRING/'mechanics.py',
            OLD/'primary_centres.csv',OLD/'smooth_centres.csv',out/'forecasts.csv',
            out/'starting_shapes.csv',out/'join_forecasts.csv']
def locked(out):
    assert {p.name:sha(p) for p in inputs(out)}==json.loads((out/'forecast_manifest.json').read_text())
    return read(out/'forecasts.csv')

def prepare(out):
    out.mkdir(exist_ok=False)
    start=time.perf_counter()
    centres,allj,shapes=[],[],[]
    for k,(name,n,pitch,load) in enumerate(grid(),1):
        b=helix(n,pitch,load,96)
        for w in WIDTHS:
            a=Initial(b,w/100)
            info=dict(case=name,turns=n,pitch_mm=pitch,mass_fraction=load,s=w/100)
            for i in range(n):
                shapes.append(dict(**info,coil=i+1,U0_uJ=a.turn_uj[i],share=a.u0[i],
                      start_z_um=a.z0[4*i]*1.e6,end_z_um=a.z0[4*i+4]*1.e6,
                      extension_um=(a.z0[4*i+4]-a.z0[4*i])*1e6))
            for j in range(1,n):
                allj.append(dict(**info,join=j,uniform=2*(1-j/n),geometry=a.front[j-1]))
            centres.append(dict(**info,energy_uJ=a.total*1e6,initial_moving_uJ=a.turn_uj[:n//2].sum(),
                   initial_fixed_uJ=a.turn_uj[n//2:].sum(),uniform=1.,geometry=a.front[n//2-1],
                   history=interpolate(n,load,w),chain=simple(n,load,32)[w],
                   chain64=simple(n,load,64)[w]))
        if k%8==0:
            print(k,'of 40 prepared',round(time.perf_counter()-start,1),flush=True)
    write(out/'starting_shapes.csv',shapes)
    write(out/'join_forecasts.csv',allj)
    write(out/'forecasts.csv',centres)
    (out/'forecast_manifest.json').write_text(json.dumps({p.name:sha(p) for p in inputs(out)},indent=2)+'\n',encoding='utf8')
    print(len(locked(out)),'forecasts verified')
if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('out',type=Path)
    prepare(p.parse_args().out)
