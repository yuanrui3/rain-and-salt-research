"""Find a shared set of locations for two distinct synthetic experiments."""
from itertools import combinations,product
import sys
import numpy as np
from storm_sites import EPS

CASES=tuple(product(('byte','continuous'),('rough','normal')))


def constraints(root,phases):
    sys.path.insert(0,str(root/'contact'))
    from transfer_panel import make,symbols,INTERVALS
    masks=set()
    for p in phases:
        rows,_=make(root,p)
        for ab in INTERVALS:
            for a,b in combinations(symbols(rows,*ab),2):
                masks.add(sum(1<<i for i in range(16) if a[i]!=b[i]))
    # Every pair must differ at two retained locations before erasure.
    return sorted(masks,key=int.bit_count)


def bounds(details,panel):
    def minimum(v):
        return (v.sum(axis=1)-v.max(axis=1)).mean()/(len(panel)-1)
    for tag,c in CASES:
        a,b=[details[m,tag,c][0][:,panel] for m in ('main','both')]
        energy=minimum(b-a)
        denom=np.sqrt(-minimum(-a))+np.sqrt(-minimum(-b))
        assert denom>0
        # The ratio is a lower bound only when the numerator is positive.
        yield energy,energy/denom if energy>0 else 0.


def search(root,details,phases):
    masks=constraints(root,phases)
    for k in range(6 if len(phases)==1 else 8,17):
        passed={}
        for panel in combinations(range(16),k):
            word=sum(1<<i for i in panel)
            if all((word&m).bit_count()>=2 for m in masks):
                passed[panel]=np.array(list(bounds(details,panel)))
        winners=[s for s,b in passed.items() if np.all(b[:,1]>EPS)]
        yield k,passed,winners
        if winners:
            break


def extend(root,details,phases):
    from storm_sites import PANEL
    masks=constraints(root,phases)
    for k in range(7 if len(phases)==1 else 8,17):
        choices=[]
        for add in combinations(sorted(set(range(16))-set(PANEL)),k-6):
            panel=tuple(sorted(PANEL+add))
            word=sum(1<<i for i in panel)
            if all((word&m).bit_count()>=2 for m in masks):
                if all(b>EPS for e,b in bounds(details,panel)):
                    choices.append(add)
        yield k,choices
        if choices:
            break


def witness(details,panel):
    a,b=[details[m,'continuous','normal'][0][:,panel] for m in ('main','both')]
    drop=(b-a).argmax(axis=1)
    keep=np.arange(len(panel))[None,:]!=drop[:,None]
    return np.sqrt(b[keep].mean())-np.sqrt(a[keep].mean())
