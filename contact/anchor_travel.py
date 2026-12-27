"""Conditional separation under a distance-based limit on error change."""
from itertools import product
from math import ceil
import numpy as np
from anchor_phase import A,B,phase_codes,LEVELS
from anchor_short_transfer import ORDERS


def solve(u,v,x,y,travel):
    states = set()
    for k,(p,q) in enumerate(zip(u,v,strict=True)):
        pairs = [(a,b) for a,b in product(range(-1,2),repeat=2) if p+a==q+b]
        if not k:
            states = set(pairs)
            continue
        dx,dy = [1+int(travel and abs(t[k]-t[k-1])>4) for t in (x,y)]
        states = {(a,b) for a,b in pairs if any(abs(a-c)<=dx and abs(b-d)<=dy for c,d in states)}
    return bool(states)


def direct(u,v,x,y,travel):
    def fits(z,d,levels):
        for k in (1,2):
            cap = min(2,max(1,ceil(abs(levels[k]-levels[k-1])/4))) if travel else 1
            if abs(z[k]-d[k]-z[k-1]+d[k-1])>cap:
                return False
        return True
    readings = [range(max(p,q)-1,min(p,q)+2) for p,q in zip(u,v,strict=True)]
    return any(fits(z,u,x) and fits(z,v,y) for z in product(*readings))


def triples(q,a,b):
    ok = np.all(abs(q[A][:,[a,b]]-q[B][:,[a,b]])<=2,axis=1)
    s,t = q[A[ok]],q[B[ok]]
    mask = abs(s[:,:,None]-t[:,None,:])<=2
    mask[:,LEVELS,LEVELS] = False
    for n,i,j in zip(*np.nonzero(mask),strict=True):
        x,y = [a,b,int(i)],[a,b,int(j)]
        yield s[n,x].tolist(),t[n,y].tolist(),x,y


def main():
    known = {(100,'neural'):[0,None,120,None],(100,'reference'):[0,None,118,None],
             (261,'neural'):[0,194,97,195],(261,'reference'):[0,135,82,198]}
    print('first mode order_a order_b independent fixed distance regained')
    for start,end in ((100,261),(261,389)):
        for mode in ('neural','reference'):
            counts = np.zeros((4,3),int)
            for seed in range(start,end):
                q,diff = phase_codes(mode,seed)
                assert not diff and 0<q.min() and q.max()<255
                assert np.all(np.diff(np.sort(q,axis=1),axis=1)>2)
                for k,(a,b) in enumerate(ORDERS):
                    for row in triples(q,a,b):
                        result = [solve(*row,d) for d in (False,True)]
                        assert result==[direct(*row,d) for d in (False,True)]
                        assert result[0]<=result[1]
                        counts[k] += [1,*result]
            for order,(n,f,d),target in zip(ORDERS,counts,known[start,mode],strict=True):
                assert f<=d<=n and (target is None or f==target)
                print(start,mode,*order,n,f,d,d-f)


if __name__=='__main__':
    main()
