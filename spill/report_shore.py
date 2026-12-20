"""Report the frozen ledger comparison and propagate inputs through two materials."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import combinations, product
from math import fsum, sqrt
from pathlib import Path
import sys
import numpy as np

from shore import histories, verify, HEIGHTS

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from materials.ice import evaluate, load_model
from trampling.check_readout import sample

EPS = 1e-12
UV = tuple(product((.125,.375,.625,.875),repeat=2))


def label(events):
    return ','.join(map(str,events))


def materials(state,mode,model):
    inputs = np.asarray(state.profile,dtype=float)
    main = evaluate(np.array(UV),inputs,0,1,model,mode)
    independent = [sample(mode=='neural',u,v,float(x))
                   for (u,v),x in zip(UV,state.profile,strict=True)]
    np.testing.assert_allclose(main,independent,atol=EPS,rtol=0,equal_nan=False)
    return main,independent


def distance(a,b,normal):
    columns = slice(0,3) if normal else slice(3,4)
    difference = a[0][:,columns]-b[0][:,columns]
    main = float(np.sqrt(np.mean(np.sum(np.square(difference),axis=1))))
    scalar = sqrt(fsum((x[i]-y[i])**2 for x,y in zip(a[1],b[1],strict=True)
                       for i in ((0,1,2) if normal else (3,)))/len(UV))
    assert abs(scalar-main) <= EPS
    return main


def metric(pairs,values,normal):
    distances = [distance(values[a],values[b],normal) for a,b in pairs]
    high = max(distances)
    first = min(p for p,d in zip(pairs,distances,strict=True) if high-d <= EPS)
    return sum(d>EPS for d in distances),high,first


def group_report(states):
    groups = defaultdict(list)
    for h,record in states.items():
        groups[record.key].append(h)
    pairs = []
    print('final spill unmet peak histories profiles pairs changed fraction')
    for key,events in sorted(groups.items()):
        members = list(combinations(sorted(events),2))
        pairs.extend(members)
        different = sum(states[a].profile != states[b].profile for a,b in members)
        fraction = str(F(different,len(members))) if members else 'undefined'
        print(*key,len(events),len({states[h].profile for h in events}),
              len(members),different,fraction)
    pairs.sort()
    count = len(pairs)
    print('histories groups nonsingletons profiles pairs')
    print(len(states), len(groups), sum(len(h)>1 for h in groups.values()),
          len({state.profile for state in states.values()}), count)
    print('schedule_checks max_records max_absolute_error')
    print(sum(2**(len(h)-1) for h in states),max(len(r.records) for r in states.values()),0)
    if not count:
        raise ValueError('no comparable histories')
    delta = [max(abs(x-y) for x,y in zip(states[a].profile,states[b].profile,strict=True))
             for a,b in pairs]
    changed = sum(v>0 for v in delta)
    print('changed fraction max_difference first_pair')
    print(changed,F(changed,count),max(delta),*(label(h) for h in pairs[delta.index(max(delta))]))
    return pairs


def report():
    states = {h:verify(h) for h in histories()}
    pairs = group_report(states)
    assert len(UV) == len(HEIGHTS)
    constant = np.tile([0.,0.,1.,.5],(len(UV),1))
    values = dict.fromkeys(states,(constant,constant.tolist()))
    for normal in (False,True):
        assert metric(pairs,values,normal)[:2] == (0,0)
    model = load_model()
    print('material channel above_tolerance maximum half_maximum first_pair')
    for mode in ('reference','neural'):
        values = {h:materials(s,mode,model) for h,s in states.items()}
        for normal in (False,True):
            count,maximum,witness = metric(pairs,values,normal)
            print(mode,'normal' if normal else 'roughness',count,
                  f'{maximum:.14e}',f'{maximum/2:.14e}',*(label(h) for h in witness))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report()
