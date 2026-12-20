"""Frozen passage comparison. Run with assertions enabled."""
import numpy as np

from gate import histories, geometry, ledger, compare, SCHEDULES, METHODS, SITES
from report_shore import label, materials, distance, EPS, UV, load_model


def row(name,method,branches):
    changed = errors = high = 0
    witness = site = '-'
    for h,(a,b) in sorted(branches.items()):
        changed += a!=b
        for xy,u,v in zip(SITES,a,b,strict=True):
            d = abs(u-v)
            errors += d!=0
            if d>high:
                high,witness,site = d,label(h),label(xy)
    print(name,method,changed,len(branches),errors,16*len(branches),high,witness,site)
    return witness


def channels(primary):
    assert UV==tuple(((2*x+1)/8,(2*y+1)/8) for x,y in SITES)
    blank = np.tile([0.,0.,1.,.5],(16,1))
    fixed = (blank,blank.tolist())
    assert all(distance(fixed,fixed,n)==0 for n in (False,True))
    print('material channel changed histories maximum first')
    model = load_model()
    for mode in ('reference','neural'):
        pairs = {h:tuple(materials(state,mode,model) for state in both)
                 for h,both in primary.items()}
        for normal in (False,True):
            d = {h:distance(a,b,normal) for h,(a,b) in pairs.items()}
            high = max(d.values())
            first = min(h for h,v in d.items() if high-v<=EPS)
            print(mode,'normal' if normal else 'roughness',sum(v>EPS for v in d.values()),
                  len(d),f'{high:.14e}',label(first) if high else '-')


def report():
    graphs,costs,leaks = geometry()
    histories_by_level = {h:ledger(h) for h in histories()}
    print('leak_levels',label(leaks))
    print('schedule masks distinct max_records')
    states = {}
    for name,schedule in SCHEDULES.items():
        data = {h:compare(h,z,schedule,graphs,costs) for h,(z,_) in histories_by_level.items()}
        states[name] = data
        print(name,32*len(data),sum(x[2] for x in data.values()),max(x[3] for x in data.values()))
    print('schedule method changed histories site_errors sites maximum first location')
    for name,data in states.items():
        strata = [('all',list(data))]
        if name=='opening':
            for tag,positive in [('spill',True),('zero',False)]:
                strata.append((tag,[h for h in data if (histories_by_level[h][1]>0)==positive]))
        for tag,group in strata:
            for method in METHODS:
                row(name+'_'+tag,method,{h:(data[h][0].profile,data[h][1][method].profile)
                                         for h in group})
    primary = {h:(states['open'][h][0],states['opening'][h][0]) for h in histories_by_level}
    witness = row('matched','open-opening',{h:(a.profile,b.profile) for h,(a,b) in primary.items()})
    if witness!='-':
        z,_ = histories_by_level[tuple(map(int,witness.split(',')))]
        print('witness_peak_final',max(z),z[-1])
    channels(primary)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report()
