"""Exact cell bounds for a conjunction of strict signs."""
from itertools import product
from fractions import Fraction
from assignment import interval


def envelopes(fields, n, direction):
    """Each field has integer samples at the nine nodes {-1,0,1} squared."""
    nodes = set(product((-1,0,1),repeat=2))
    if (type(n) is not int or n<1 or type(direction) is not int or direction not in (-1,1)
            or not fields or any(set(f)!=nodes or any(type(v) is not int for v in f.values())
                                 for f in fields)):
        raise ValueError('invalid fields or grid')
    size = 2*n
    low = [[1]*size for _ in range(size)]
    high = [[1]*size for _ in range(size)]
    for f in fields:
        def line(i):
            s,x = (1 if i>=0 else -1), abs(i)
            a,b,c = [direction*((n-x)*f[0,t]+x*f[s,t]) for t in (-1,0,1)]
            return [b*n+j*(b-a) for j in range(-n,0)]+[b*n+j*(c-b) for j in range(n+1)]
        row = line(-n)
        for i in range(size):
            next_row = line(i+1-n)
            for j in range(size):
                box = row[j],row[j+1],next_row[j],next_row[j+1]
                if max(box)<=0:
                    high[i][j] = low[i][j] = 0
                elif min(box)<0:
                    low[i][j] = 0
            row = next_row
    return low,high


def reflected(grid):
    n = len(grid)//2
    return [[sum(grid[x][y] for x in (n-i-1,n+i) for y in (n-j-1,n+j))
             for j in range(n)] for i in range(n)]


def solve(low, high):
    n = len(low)
    general = interval(low, high)
    symmetric = interval(reflected(low), reflected(high), 4)
    iid = tuple(Fraction(sum(map(sum,m)),n*n) for m in (low,high))
    for k in range(2):
        if not general[0][k]<=symmetric[0][k]<=iid[k]<=symmetric[1][k]<=general[1][k]:
            raise ArithmeticError('containment failed')
    return general,symmetric,iid
