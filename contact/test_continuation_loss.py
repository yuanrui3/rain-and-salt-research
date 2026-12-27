"""Independent shortest routes and collisions after explicit one-site losses."""
from pathlib import Path
from itertools import combinations
import numpy as np
from test_transfer_panel import independent
from continuation_loss import S,analyze,motion


def shortest():
    for a in range(-16,-1):
        for b in range(13):
            down=(-1,)*(-2-a)
            up=(1,)*(b+2)
            if b==0:
                routes=[down]
            elif a==-2:
                routes=[up]
            else:
                routes=[down+(1,)*(b-a),up+(-1,)*(b-a)]
            t=min(map(len,routes))
            if t<=14:
                yield (a,b),[s for s in routes if len(s)==t]


def verify(root):
    routes=dict(shortest())
    for t,layer in enumerate(motion()):
        assert {(a,b) for x,a,b in layer}=={k for k,v in routes.items() if len(v[0])<=t}
    shared=set(routes)
    table=[]
    for seed,result,span,passed in analyze(root):
        if seed!='All':
            values=np.diff(np.floor(255*independent(root,seed)+.5).astype(int),axis=1)
            hidden={}
            for z in range(-16,13):
                pairs=set()
                for sites in combinations(S,5):
                    p=values[list(sites),111+z:144+z].T
                    i,j=np.where(np.triu((p[:,None]==p[None,:]).all(axis=2),1))
                    pairs.update(zip(i,j))
                hidden[z]=pairs
            valid={(a,b) for a,b in routes if not set.intersection(*(hidden[z] for z in range(a,b+1)))}
            shared&=valid
        else:
            valid=shared
        assert valid==passed
        failures=set(routes)-valid
        assert span==1+max(b-a for a,b in failures)
        paths=[(len(s),s,a,b) for a,b in valid for s in routes[a,b]]
        t,seq,a,b=min(paths)
        assert result==(t,sum(k==t for k,*_ in paths),seq,a,b)
        assert seq==(-1,)*t and b==0
        table.append(f'| {seed} | {t} | {result[1]} | {a} to {b} | {span} |')
    return table


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    report=Path(__file__).with_name('ContinuationLoss.md').read_text().splitlines()
    assert verify(Path(__file__).resolve().parents[1])==[r for r in report if r.startswith(('| 10','| All '))]
    print('PASS all reachable intervals, shortest routes and changing losses')
