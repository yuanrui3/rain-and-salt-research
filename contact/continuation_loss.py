"""Continue the fixed downward prefix under known changing losses."""
from itertools import combinations
from changing_loss import S,baseline
from pathlib import Path


def motion():
    layer={(-2,-2,0):(1,())}
    for t in range(15):
        assert sum(v[0] for v in layer.values())==3**t
        yield layer
        nxt={}
        for (x,a,b),(n,seq) in layer.items():
            for step in (-1,0,1):
                y=x+step
                k=y,min(y,a),max(y,b)
                m,old=nxt.get(k,(0,seq+(step,)))
                nxt[k]=m+n,min(old,seq+(step,))
        layer=nxt


def cover(rows):
    out={}
    for z in range(-16,13):
        words=[tuple(rows[j][d+z+1]-rows[j][d+z] for j in S) for d in range(111,144)]
        out[z]={i for i,(p,q) in enumerate(combinations(words,2))
                if sum(a!=b for a,b in zip(p,q))>=2}
    return out


def analyze(root):
    paths=list(motion())
    intervals={(a,b) for _,a,b in paths[-1]}
    wins={}
    for seed,rows in baseline(root).items():
        good=cover(rows)
        wins[seed]={(a,b) for a,b in intervals if len(set().union(*(good[z] for z in range(a,b+1))))==528}
    wins['All']=set.intersection(*wins.values())
    for seed,ok in wins.items():
        answer=None
        for t,layer in enumerate(paths):
            successes=[(seq,n,a,b) for (_,a,b),(n,seq) in layer.items() if (a,b) in ok]
            if successes:
                seq,_,a,b=min(successes)
                answer=(t,sum(item[1] for item in successes),seq,a,b)
                break
        span=next((s for s in range(2,17) if all(b-a<s or (a,b) in ok for a,b in intervals)),None)
        yield seed,answer,span,ok
