"""Minimum count of changed readings that can reverse a point-template vote."""
from fractions import Fraction as F
from itertools import product
from collections import Counter
from pathlib import Path
import runpy
from ring_decode import make,intersect,volume,margin,quant,span


def changes(center,box,own,opp):
    best = None
    for y in opp:
        for r in range(min(span(box,z)[1] for z in own)):
            allowed = intersect(box,y,r)
            if not volume(allowed):
                continue
            paths = {0:()}
            for i,(lo,hi) in enumerate(allowed):
                future = {}
                for v in range(lo,hi+1):
                    mask = sum(1<<j for j,z in enumerate(own) if abs(z[i]-v)>r)
                    delta = () if v==center[i] else ((i,v),)
                    for prior,edits in paths.items():
                        key = mask|prior
                        choice = edits+delta
                        if key not in future or (len(choice),choice)<(len(future[key]),future[key]):
                            future[key] = choice
                paths = future
            candidate = paths.get((1<<len(own))-1)
            if candidate is not None and (best is None or (len(candidate),candidate)<(len(best),best)):
                best = candidate
    return best


def histogram(center,box,own,opp):
    # Count codes at each edit distance inside every opposing ball and
    # outside all correct balls. Counts can repeat across balls or radii.
    out = Counter()
    for y in opp:
        for r in range(1+max(max(abs(a-v),abs(b-v)) for (a,b),v in zip(box,y))):
            region = intersect(box,y,r)
            if not volume(region):
                continue
            for mask in range(1<<len(own)):
                sub = region
                for j,z in enumerate(own):
                    if mask>>j&1:
                        sub = intersect(sub,z,r)
                if not volume(sub):
                    continue
                coeff = [1]
                for (a,b),v in zip(sub,center):
                    same = int(a<=v<=b)
                    different = b-a+1-same
                    coeff = [same*x+different*y for x,y in zip(coeff+[0],[0]+coeff)]
                for k,num in enumerate(coeff):
                    out[k] += (-1)**mask.bit_count()*num
    assert all(n>=0 for n in out.values())
    return min((i for i,n in out.items() if n),default=None)


def cost(edits):
    return len(edits) if edits is not None else None


def singles(center,box,own,opp):
    if margin(center,own,opp)<0:
        return ()
    for i,(lo,hi) in enumerate(box):
        for v in range(lo,hi+1):
            if v!=center[i] and margin(center[:i]+(v,)+center[i+1:],own,opp)<0:
                return ((i,v),)
    return None


def controls():
    box = ((0,2),)*2
    pts = list(product(range(3),repeat=2))
    for i,j in product(range(9),repeat=2):
        own = [pts[i],pts[(i+1)%9],pts[(i+5)%9]]
        opp = [pts[j],pts[(j+2)%9]]
        center = pts[i]
        brute = min((sum(a!=b for a,b in zip(x,center)) for x in pts
                     if margin(x,own,opp)<0),default=None)
        assert brute==cost(changes(center,box,own,opp))==histogram(center,box,own,opp)
    assert cost(changes((0,0),box,[(0,0)],[(2,2)]))==2


def report(data):
    root = Path(__file__).resolve().parent
    full = [row.split() for row in (root/'ring-decode.txt').read_text().splitlines()]
    reduced = [row.split() for row in (root/'ring-box-decode.txt').read_text().splitlines()]
    for m,b in product(range(2),repeat=2):
        labels = ['RN'[m],'RN'[b]]
        counts = [Counter(),Counter()]
        first = None
        for i,panel in enumerate(data):
            for h,s in product(range(2),range(3)):
                center,box,intervals = make(panel[h,2*s+m])
                own,opp = [[make(panel[t,2*j+b])[0] for j in range(3)] for t in (h,1-h)]
                assert margin(center,own,opp)>0
                for vertical in (0,1):
                    allowed = tuple((v,v) if vertical and k%5!=4 else bounds
                                    for k,(bounds,v) in enumerate(zip(box,center)))
                    edits = changes(center,allowed,own,opp)
                    assert singles(center,allowed,own,opp)==(edits if edits and len(edits)==1 else None)
                    counts[vertical][cost(edits)] += 1
                    if edits is None:
                        continue
                    x = list(center)
                    for k,v in edits:
                        assert allowed[k][0]<=v<=allowed[k][1] and v!=center[k]
                        lo,hi = intervals[k]
                        z = max(lo,F(2*v-1,510))
                        assert lo<=z<=hi and quant(z)==v
                        x[k] = v
                    assert margin(x,own,opp)<0
                    if len(edits)>1:
                        assert histogram(center,allowed,own,opp)==len(edits)
                    if vertical and len(edits)==1 and first is None:
                        k,v = edits[0]
                        def scores(a):
                            return tuple(max(abs(p-q) for p,q in zip(a,z)) for z in own+opp)
                        first = (i,h,s,k//5,center[k],v,*scores(center),*scores(x))
        a, = [int(row[8]) for row in full if row[:3]==['5']+labels]
        v, = [int(row[-1]) for row in reduced if row[:5]==['point','vertical','only']+labels]
        for name,ctr,total in zip(('all','vertical'),counts,(a,v)):
            assert sum(ctr.values())==96 and 96-ctr[None]==total
            print(*labels,name,'never',ctr[None],'cost:count',
                  *(f'{x}:{ctr[x]}' for x in sorted(k for k in ctr if k is not None)))
        print(*labels,'first vertical',*(first or ('none',)))


if __name__=='__main__':
    controls()
    from ring_phase import build
    study = runpy.run_path(str(Path(__file__).resolve().parents[1]/'acquisition/study.py'))
    model = study['load_model']()
    rime = study['observations']()[:,0,:]
    report([build(study,model,rime,i) for i in range(16)])
