"""Transfer a fixed six-site observation rule between existing synthetic phases."""
from pathlib import Path
import sys
from itertools import product,combinations
from fractions import Fraction as F
import numpy as np
from panel_fault import best,margin
from passive import good,PANELS,UP
S=(0,1,4,7,11,13)
INTERVALS=((0,2),(1,1),(2,0))


def make(root,seed):
    sys.path.insert(0,str(root/'materials'))
    from ice import evaluate
    uv=np.array(list(product((1,3,5,7),repeat=2)))/8
    table=evaluate(np.tile(uv,(256,1)),np.repeat(np.arange(256)/255,16),seed,1)
    fields=table[:,3].reshape(256,16).T
    assert margin(fields,8)>F(1,10**12)
    rows=[tuple(int(F(float(x))*255+F(1,2)) for x in col) for col in fields]
    return rows,fields


def symbols(rows,a,b):
    return [tuple(tuple(row[i+z+1]-row[i+z] for z in range(-a,b+1)) for row in rows)
            for i in range(111,144)]


def worst(rows,intervals):
    result=[]
    for a,b in intervals:
        words=symbols(rows,a,b)
        for drop in S:
            labels={}
            for i,w in enumerate(words):
                labels.setdefault(tuple(w[j] for j in S if j!=drop),[]).append(i-16)
            pair=next((v[:2] for v in labels.values() if len(v)>1),None)
            result.append((len(labels),a,b,drop,pair))
    return min(result)


def guarantee(rows):
    # A path with larger span contains at least one smaller
    # reachable interval, since span increases one unit at a time.
    for span in range(2,17):
        windows=[(a,span-a) for a in range(span+1) if span+min(a,span-a)<=16]
        if worst(rows,windows)[0]==33:
            return span
    return None


def study(root):
    joint=np.ones(len(PANELS),dtype=bool)
    masks=set()
    summaries=[]
    assert PANELS[UP]==S
    for seed in range(100,104):
        rows,fields=make(root,seed)
        wins=np.logical_and.reduce([good(rows,a,b) for a,b in INTERVALS])
        w=worst(rows,INTERVALS)
        assert bool(wins[UP])==(w[0]==33)
        if seed==100:
            assert wins[UP] and wins.sum()==9
        joint &= wins
        for a,b in INTERVALS:
            for u,v in combinations(symbols(rows,a,b),2):
                masks.add(sum(1<<i for i in range(16) if u[i]!=v[i]))
        summaries.append((seed,int(wins.sum()),w,guarantee(rows),float(margin(fields,8))))
    return summaries,int(joint.sum()),best(masks,2)


if __name__=='__main__':
    print(study(Path(__file__).resolve().parents[1]))
