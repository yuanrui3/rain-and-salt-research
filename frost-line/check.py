"""Separate primal witness and Fourier–Motzkin rejection checks."""
from fractions import Fraction as F
from itertools import product


def possible(inequalities):
    # Row (a,b,...,c) stands for ax+by+...+c >= 0.
    while len(inequalities[0]) > 1:
        pos = [r for r in inequalities if r[0]>0]
        neg = [r for r in inequalities if r[0]<0]
        nxt = [r[1:] for r in inequalities if not r[0]]
        for p in pos:
            for n in neg:
                nxt.append(tuple(p[0]*y-n[0]*x for x,y in zip(p[1:],n[1:],strict=True)))
        if not nxt:
            return True
        inequalities = list(set(nxt))
    return all(row[0]>=0 for row in inequalities)


def check(rows, points, failures):
    if points is not None:
        assert not failures and len(rows)==len(points)
        left,right = min(points),max(points)
        axis = next((i for i,(a,b) in enumerate(zip(left,right)) if a!=b),None)
        for row,p in zip(rows,points,strict=True):
            t = F(0) if axis is None else F(p[axis]-left[axis],right[axis]-left[axis])
            assert 0<=t<=1
            for (lo,hi),x,a,b in zip(row,p,left,right,strict=True):
                assert lo<=x<=hi and x==a+(b-a)*t
        return True
    active = [i for i,col in enumerate(zip(*rows)) if any(l>v for l,h in col for u,v in col)]
    d = len(active)
    assert d>1 and set(failures)=={(1,)+tail for tail in product((-1,1),repeat=d-1)}
    for signs,cycles in failures.items():
        vectors = [tuple(int(i==j) for j in range(d)) for i in range(d)]
        for cycle in cycles:
            assert 2<=len(cycle)<=d
            coeff = [F(0)]*d
            for ix,(i,j,k) in enumerate(cycle):
                assert i==cycle[ix-1][1] and 0<=i<d and 0<=j<d and 0<=k<len(rows)
                coeff[i] += max(signs[i]*v for v in rows[k][active[i]])
                coeff[j] -= min(signs[j]*v for v in rows[k][active[j]])
            vectors.append(coeff)
        # Substitute the final variable as 1 minus the sum of the others.
        assert not possible([tuple(x-v[-1] for x in v[:-1])+(v[-1],) for v in vectors])
    return False
