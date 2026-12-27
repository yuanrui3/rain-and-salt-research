"""Affine lighting reconstruction and exact lower certificates."""
from itertools import product
from dtu_lights import PATTERNS,rank

ROWS = {i:tuple(map(int,p))+(1,) for i,p in enumerate(('00000',)+PATTERNS)}
MODES = ('zero','unknown','dark')


def responses(v):
    return {j:sum(x*y for x,y in zip(row,v,strict=True)) for j,row in ROWS.items()}


def certificates():
    # Pick output coordinates subject to P1+P6=P2+P7=P4+B.
    for b,p1,p2,p3,p4,p5 in product(range(-3,4),repeat=6):
        y1 = p4-p5
        yield (y1,p1-b-y1,p2-p1,p3-p2,p4-p3,b)


def solve():
    # The search box is just a source of witnesses. Equality certifies optimality.
    dual = {}
    for v in certificates():
        q = responses(v)
        for target in (1,2,4,6,7):
            if q[target]<=0 or any(abs(q[j])>1 for j in range(1,8) if j!=target):
                continue
            for mode in MODES:
                if mode=='zero' and q[0] or mode=='dark' and abs(q[0])>1:
                    continue
                key = (mode,target)
                item = (q[target],-sum(map(abs,v)),v)
                dual[key] = max(item,dual.get(key,item))
    for mode in MODES:
        rows = {i:(row[:-1] if mode=='zero' else row)
                for i,row in ROWS.items() if i or mode=='dark'}
        full = rank(rows.values())
        for target in range(1,8):
            keep = {j:v for j,v in rows.items() if j!=target}
            r = rank(keep.values())
            if r<full:
                v = {3:(0,0,0,1,-1,0),5:(-1,1,0,0,0,0),
                     4:(1,0,0,0,1,-1)}[target]
                q = responses(v)
                assert q[target]==1 and all(q[j]==0 for j in keep)
                assert mode!='zero' or v[-1]==0
                yield mode,target,full,r,{},v
                continue
            if mode=='unknown':
                signs = {1:1,6:1,2:-1,7:-1}
                weights = {j:-s*signs[target] for j,s in signs.items() if j!=target}
            elif target==4:
                weights = {1:1,6:1}
            else:
                weights = {4:1,7-target if target in (1,6) else 9-target:-1}
            if mode=='dark':
                weights[0] = 1-sum(weights.values())
            assert set(weights)<=keep.keys()
            for col,x in enumerate(rows[target]):
                assert x==sum(w*keep[j][col] for j,w in weights.items())
            bound,_,v = dual[mode,target]
            assert bound==sum(map(abs,weights.values()))
            yield mode,target,full,r,weights,v


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    for row in solve():
        print(*row)
