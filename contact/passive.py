"""Count fixed-panel success over a stipulated observed walk."""
from itertools import combinations
from collections import Counter
from pathlib import Path
import numpy as np
from panel_fault import tables

PANELS=list(combinations(range(16),6))
UP=PANELS.index((0,1,4,7,11,13))
WORDS=np.array([sum(1<<j for j in panel) for panel in PANELS],dtype=np.int32)
WEIGHTS=np.array([j.bit_count() for j in range(65536)],dtype=np.uint8)


def good(rows,a,b):
    # One lost site requires at least two site differences per pair.
    symbols=[[tuple(row[t+1]-row[t] for t in range(j-a,j+b+1)) for row in rows]
             for j in range(111,144)]
    masks={sum(1<<k for k in range(16) if u[k]!=v[k]) for u,v in combinations(symbols,2)}
    valid=np.ones(len(PANELS),dtype=bool)
    minimal=[]
    for m in sorted(masks,key=int.bit_count):
        if all(m&x!=x for x in minimal):
            valid &= WEIGHTS[WORDS&m]>=2
            minimal.append(m)
            if not valid.any():
                break
    return valid


def walks():
    layer=Counter({(0,0,0):1})
    for t in range(17):
        totals=Counter()
        for (x,a,b),num in layer.items():
            totals[a,b]+=num
        assert sum(totals.values())==3**t
        yield totals
        nxt=Counter()
        for (x,a,b),num in layer.items():
            for y in (x-1,x,x+1):
                nxt[y,max(a,-y),max(b,y)]+=num
        layer=nxt


def study(rows):
    counts=list(walks())
    valid={ab:good(rows,*ab) for ab in counts[-1]}
    for span in range(2,17):
        ok=np.logical_and.reduce([v for (a,b),v in valid.items() if a+b>=span])
        if ok.any():
            break
    return counts,valid,span,np.flatnonzero(ok)


if __name__=='__main__':
    rows=next(tables(Path(__file__).resolve().parents[1]))[-1]
    counts,valid,span,ok=study(rows)
    print(span,len(ok),PANELS[ok[0]] if len(ok) else None)
    for ab in [(0,2),(1,1),(2,0)]:
        print(ab,valid[ab].sum(),valid[ab][UP])
    for t in (2,4,8,16):
        scores=sum(n*valid[k] for k,n in counts[t].items())
        print(t,scores[UP],scores.max(),(scores==scores.max()).sum(),PANELS[scores.argmax()])
