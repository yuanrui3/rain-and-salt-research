"""Exact four-row selection and independent minimum-norm prediction weights."""
from fractions import Fraction as F
from math import sqrt
import numpy as np
from lost_light import covariance,form


def check(n):
    s,c = F(2*n,n*n+1),F(n*n-1,n*n+1)
    lamps = dict(A=(F(5,13),0,F(12,13)),B=(-F(5,13),0,F(12,13)),
                 C=(0,s,c),D=(0,-s,c),E=(0,F(4,5),F(3,5)))
    z = (0,0,1)
    panels = dict(axis=[z],fixed=[z,(F(3,5),0,F(4,5)),(0,F(3,5),F(4,5))],
                  closing=[z,(s,0,c),(3*s/5,4*s/5,c)])
    for name,rows in panels.items():
        assert all(sum(x*x for x in q)==1 and q[2]>0 and q not in lamps.values() for q in rows)
        m = len(rows)
        panel = np.array(rows,dtype=float)
        lam,vectors = np.linalg.eigh(panel.T @ panel / m)
        low = lam[0]
        assert (low==0)==(m==1)
        if m>1:
            np.testing.assert_allclose(low,np.linalg.svd(panel,compute_uv=False)[-1]**2/m,
                                       rtol=1e-6,atol=1e-16)
        # Verify equality in the trace bound on a synthetic rank-one covariance.
        direction = vectors[:,0]
        assert abs(np.mean((panel @ direction)**2)-low)<1e-14
        scores,lat,numeric = {},{},{}
        for key in lamps:
            kept = [r for k,r in lamps.items() if k!=key]
            rank,cov = covariance(kept)
            assert rank==3
            mat = np.array(kept,dtype=float)
            queries = np.vstack([panel,np.eye(3)])
            weights,_,k,_ = np.linalg.lstsq(mat.T,queries.T,rcond=None)
            assert k==3
            np.testing.assert_allclose(mat.T @ weights,queries.T,atol=1e-8,rtol=1e-8)
            variances = [form(q,cov,q) for q in rows]
            diag = [cov[i][i] for i in range(3)]
            raw = np.sum(weights**2,axis=0)
            np.testing.assert_allclose(raw,list(map(float,variances+diag)),atol=1e-8,rtol=1e-8)
            scores[key] = sum(variances)/m
            lat[key] = diag[1]
            numeric[key] = raw[:m].mean()
            assert low*float(sum(diag))<=float(scores[key])+1e-8
        winners = [k for k in lamps if scores[k]==min(scores.values())]
        assert all(abs(numeric[k]-min(numeric.values()))<=1e-8 for k in winners)
        worst = max(lat[k] for k in winners)/min(lat.values())
        print(n,name,'%.6e'%low,''.join(winners),'%.8f'%float(min(scores.values())),'%.7f'%sqrt(worst))


if __name__=='__main__':
    print('denominator panel min-eigenvalue omitted min-mean-variance worst-Y-ratio')
    for n in (10,100,1000,10000):
        check(n)
