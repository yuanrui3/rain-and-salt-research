"""Exact ranking conditional on the computed linear endpoint values."""
from collections import Counter
from clip_segments import F,segments,encode,value
from clip_roots import scan,sign
from patch_drift import read,light,np


def records():
    pred,ref = read()
    target = np.broadcast_to(light(ref,'float'),(164,2,2,16,33))[...,9:17]
    out = Counter()
    for k,w in [('both',1),('main',-1)]:
        x = light(pred[k],'float')[...,9:17]
        cells = np.concatenate([x,target],axis=2).transpose(0,1,3,4,2).reshape(-1,4)
        assert cells.shape==(41984,4)
        for row in cells.tolist():
            out[tuple(row)] += w
    # Keep zero net counts to include cancelled breakpoints.
    return encode((w,row) for row,w in out.items())


def direct(rows,t):
    # Scale by the probe denominator before clipping.
    t = F(t)
    n,d = t.numerator,t.denominator
    total = 0
    for weight,row in rows:
        if weight:
            a,b,c,e = (min(n,x*d) for x in row)
            total += weight*((a-c)-(b-e))**2
    return F(total,d*d)


def run():
    unit,rows = records()
    lo,hi = unit//64,unit*16
    pieces = list(segments(rows,lo,hi))
    assert len(pieces)==1+len({x for _,r in rows for x in r if lo<x<hi})
    roots,flat = scan(pieces,unit)
    print('internal',len(pieces)-1,'isolated',len(roots),'flat',len(flat))
    for a,b in flat:
        print('zero',F(unit,b),F(unit,a))
    def audit(t):
        v = direct(rows,t)
        assert v==next(value(p,t) for l,r,p in pieces if l<=t<=r)
        return sign(v)
    for i in range(5):
        audit(lo+F(i*(hi-lo),4))
    print('limits',audit(hi),audit(lo),'gain60',audit(F(unit,60)))
    for u,v,kind in reversed(roots):
        left,right = unit/v,unit/u
        assert right-left<=F(1,10**9)
        print(kind,left,right,'approx','%.11f'%float(left))
    assert not flat and all(lo<u<=v<hi for u,v,_ in roots)
    edges = [F(lo)]+[t for u,v,_ in roots for t in (u,v)]+[F(hi)]
    signs = []
    for a,b in zip(edges[::2],edges[1::2]):
        assert a<b
        signs.append(audit((a+b)/2))
    print('signs',*reversed(signs))
    assert all(signs[i]*signs[i+1]==(-1 if 'cross' in kind else 1)
               for i,(_,_,kind) in enumerate(roots))
    return unit,rows,pieces,roots


if __name__=='__main__':
    run()
