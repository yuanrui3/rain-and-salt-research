"""Search for bases numerically, then reconstruct their certificates exactly."""
from fractions import Fraction as F
from itertools import product,combinations
from pathlib import Path
import numpy as np

POINTS = list(product(range(5),repeat=3))


def matrix(order):
    # Constant, four indicators per coordinate, then two-way products.
    a,b = [],[]
    for k in range(order+1):
        for axes in combinations(range(3),k):
            for labels in product(range(4),repeat=k):
                a.append([int(tuple(x[j] for j in axes)==labels) for x in POINTS])
                b.append(F(1,5**k))
    return a,b


def basis_search(a,b,c):
    m,n = len(a),len(c)
    mat = np.column_stack((np.array(a,float),np.eye(m)))
    rhs = np.array(b,float)
    basis = np.arange(n,n+m)
    for phase in (1,2):
        cost = np.r_[np.zeros(n),np.ones(m)] if phase==1 else np.array(c,float)
        for _ in range(30000):
            tab = np.linalg.solve(mat[:,basis],np.column_stack((mat[:,:len(cost)],rhs)))
            prices = cost-cost[basis]@tab[:,:-1]
            prices[basis] = 0
            enter = np.flatnonzero(prices < -1e-8)
            if not len(enter):
                break
            j = enter[0]
            ok = np.flatnonzero(tab[:,j]>1e-9)
            ratios = tab[ok,-1]/tab[ok,j]
            ties = ok[ratios<=ratios.min()+1e-9]
            basis[ties[basis[ties].argmin()]] = j
        else:
            raise ArithmeticError('basis search exhausted')
        if phase==1:
            for i in np.flatnonzero(basis>=n):
                row = np.linalg.solve(mat[:,basis],mat[:,:n])[i]
                row[basis[basis<n]] = 0
                basis[i] = np.flatnonzero(abs(row)>1e-9)[0]
    return list(map(int,basis))


def solve(a,b):
    rows = [list(map(F,row))+[F(v)] for row,v in zip(a,b,strict=True)]
    for j in range(len(rows)):
        i = next(i for i in range(j,len(rows)) if rows[i][j])
        rows[j],rows[i] = rows[i],rows[j]
        pivot = rows[j][j]
        rows[j] = [v/pivot for v in rows[j]]
        for i,row in enumerate(rows):
            if i!=j and row[j]:
                rows[i] = [v-row[j]*w for v,w in zip(row,rows[j],strict=True)]
    return [row[-1] for row in rows]


def main():
    archive = (Path(__file__).parent/'action-dependence.txt').read_text().splitlines()
    lines = [r.split() for r in archive if r.startswith('offset ')]
    assert [tuple(int(x)+2 for x in r[1:4]) for r in lines]==POINTS
    for order,sign in product((1,2),(1,-1)):
        a,b = matrix(order)
        c = [sign*(int(r[4])-int(r[5])) for r in lines]
        basis = basis_search(a,b,c)
        base = [[row[j] for j in basis] for row in a]
        x = solve(base,b)
        y = solve(zip(*base,strict=True),[c[j] for j in basis])
        assert min(x)>=0
        assert all(sum(v*w for v,w in zip(y,col,strict=True))<=z
                   for col,z in zip(zip(*a,strict=True),c,strict=True))
        value = sign*sum(v*w for v,w in zip(y,b,strict=True))/(8*37696)
        print('opt',order,sign,value,f'{float(value):.12e}')
        for j,v in sorted(zip(basis,x,strict=True)):
            if v:
                print('mass',*POINTS[j],v)
        print('dual',*y)


if __name__=='__main__':
    main()
