"""One held-out lamp and one known missing observation in an invented design."""
from fractions import Fraction as Q
from math import sqrt

RAYS = ((15,0,20),(20,0,15),(25,0,0),(20,15,0),(20,-15,0),(15,12,16))
AXIS = (0,25,0)
D = range(3)


def weighted(j,factor):
    return tuple(Q(x,factor if j>=3 else 1) for x in RAYS[j])


def covariance(rows):
    # Scale observations and queries together by 25. Return rank and
    # inverse Gram matrix, with no generalized inverse for deficient fits.
    mat = [[sum(Q(r[i])*r[j] for r in rows) for j in D] +
           [Q(i==j) for j in D] for i in D]
    k = 0
    for j in D:
        piv = next((i for i in range(k,3) if mat[i][j]),None)
        if piv is None:
            continue
        mat[k],mat[piv] = mat[piv],mat[k]
        mat[k] = [x/mat[k][j] for x in mat[k]]
        for i in D:
            if i!=k:
                mat[i] = [x-mat[i][j]*y for x,y in zip(mat[i],mat[k])]
        k += 1
    return k,[r[3:] for r in mat] if k==3 else None


def form(u,c,v):
    return sum(u[i]*c[i][j]*v[j] for i in D for j in D)


def compare(target,factor):
    queries = (AXIS,RAYS[target])
    rows = {i:weighted(i,factor) for i in range(6) if i!=target}
    rank,base = covariance(list(rows.values()))
    assert rank==3
    prior = tuple(form(q,base,q) for q in queries)
    yield None,rank,prior
    for j,row in rows.items():
        k,c = covariance([r for i,r in rows.items() if i!=j])
        denom = 1-form(row,base,row)
        if k<3:
            assert denom==0
            yield j,k,None
            continue
        assert denom>0
        for i in D:
            for h in D:
                ci = sum(base[i][m]*row[m] for m in D)
                ch = sum(base[h][m]*row[m] for m in D)
                assert c[i][h]==base[i][h]+ci*ch/denom
        yield j,k,tuple(form(q,c,q) for q in queries)


def summarize(data):
    for name in ('Y','P'):
        v = 'var'+name
        z = 'ratio'+name
        for key in (v,z):
            scores = {pair:row[key] for pair,row in data.items() if row is not None}
            lo,hi = min(scores.values()),max(scores.values())
            assert key!=z or lo>=1
            print(name,'SE' if key==v else 'inflation','%.6f %.6f'%(sqrt(lo),sqrt(hi)),
                  'min',[p for p in scores if scores[p]==lo],
                  'max',[p for p in scores if scores[p]==hi])
    same = [p for p,r in data.items() if r and r['ratioP']==1 and r['ratioY']>1]
    print('unchanged P with increased Y',len(same),same)
