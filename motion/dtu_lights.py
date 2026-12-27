"""Exact leave-one-pattern-out check for the nominal switches in DTU MVS Figure 4."""
from fractions import Fraction as F

# Figure order from top to bottom, then left to right within each band.
BANDS = (2,4,4,4,2)
PATTERNS = ('11000','11100','11110','11111','01111','00111','00011')
ROWS = [tuple(int(x) for x,n in zip(bits,BANDS,strict=True) for _ in range(n))
        for bits in PATTERNS]


def rank(rows):
    basis = {}
    for row in rows:
        v = list(map(F,row))
        for col,b in sorted(basis.items()):
            alpha = v[col]
            v = [x-alpha*y for x,y in zip(v,b,strict=True)]
        pivot = next((j for j,x in enumerate(v) if x),None)
        if pivot is not None:
            basis[pivot] = [x/v[pivot] for x in v]
    return len(basis)


def evaluate():
    # A signed sum of retained images, or a signed perturbation of lamp responses.
    coefficients = {1:{4:1,6:-1},2:{4:1,7:-1},4:{1:1,6:1},
                    6:{4:1,1:-1},7:{4:1,2:-1}}
    response = {3:{11:1,15:-1},5:{3:1,1:-1}}
    full = rank(ROWS)
    for i,target in enumerate(ROWS,1):
        other = [v for j,v in enumerate(ROWS,1) if j!=i]
        r = rank(other)
        unseen = sum(x and not any(v[j] for v in other) for j,x in enumerate(target))
        if i in coefficients:
            weights = coefficients[i]
            assert i not in weights and r==full
            assert tuple(sum(ROWS[j-1][k]*w for j,w in weights.items())
                         for k in range(16))==target
            yield i,full,r,unseen,'sum',weights
        else:
            delta = response[i]
            assert r+1==full
            for j,row in enumerate(ROWS,1):
                assert sum(row[k-1]*v for k,v in delta.items())==int(i==j)
            yield i,full,r,unseen,'response',delta


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    for result in evaluate():
        print(*result)
