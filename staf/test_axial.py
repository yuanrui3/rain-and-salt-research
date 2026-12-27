"""Fixed-budget counterexample with a common axial prediction target."""
from fractions import Fraction as Q
from math import sqrt
import numpy as np
from lost_light import covariance


def panel(n):
    s,c = Q(2*n,n*n+1),Q(n*n-1,n*n+1)
    rows = dict(A=(Q(5,13),0,Q(12,13)),B=(-Q(5,13),0,Q(12,13)),
                C=(0,s,c),D=(0,-s,c),E=(0,Q(4,5),Q(3,5)))
    assert len(set(rows.values()))==5
    assert all(sum(x*x for x in row)==1 and row[2]>0 for row in rows.values())
    scores = {}
    for omit in rows:
        kept = [r for k,r in rows.items() if k!=omit]
        rank,v = covariance(kept)
        assert rank==3
        q,r = np.linalg.qr(np.array(kept,dtype=float))
        w = np.linalg.solve(r,q.T)
        np.testing.assert_allclose(w @ w.T,np.array(v,dtype=float),rtol=1e-8,atol=1e-8)
        scores[omit] = v[2][2],v[1][1]
        if omit!='E':
            assert v[2][2]>=1/sum(a[2]**2 for a in kept)>1/(2*Q(12,13)**2+2*c*c)
    p,y = scores['E']
    assert p==1/(2*Q(12,13)**2+2*c*c) and y==1/(2*s*s)
    assert scores['C'][1]<=Q(969,512) and scores['D'][1]<=Q(969,512)
    low = min(v[1] for v in scores.values())
    assert low>=Q(1,4) and y/low>=Q(256,969)/(s*s)
    best = [''.join(k for k,v in scores.items() if v[i]==min(col))
            for i,col in enumerate(zip(*scores.values()))]
    assert best[0]=='E'
    print(n,*best,*('%.7f'%sqrt(x) for x in (p,y,low,y/low)))


if __name__=='__main__':
    print('denominator best-P-omit best-Y-omit P Y min-Y Y/min-Y')
    for n in (10,100,1000,10000):
        panel(n)
