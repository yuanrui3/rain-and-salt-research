"""Exact face search on a rounded symmetric lighting matrix."""
from fractions import Fraction as F
from itertools import combinations
from patch_mixture import read,gram

SCALE = 10**21
BAND = 10**9
LIMIT = 500000


def matrix(q):
    def entry(i,j):
        x = (F(float(q[i,j]))+F(float(q[j,i])))*SCALE/2
        z = round(x)
        assert abs(2*(x-z))<=1
        return z
    return [[entry(i,j) for j in range(len(q))] for i in range(len(q))]


def stationary(m,ids):
    base = ids[-1]
    n = len(ids)-1
    a = [[m[i][j]-m[i][base]-m[j][base]+m[base][base] for j in ids[:-1]]
         +[m[base][base]-m[i][base]] for i in ids[:-1]]
    prev = 1
    for k in range(n):
        pivot = a[k][k]
        if pivot<=0:
            return 'curvature',None
        for i in range(k+1,n):
            for j in range(k+1,n+1):
                a[i][j] = (pivot*a[i][j]-a[i][k]*a[k][j])//prev
        prev = pivot
    x = [0]*n
    for k in reversed(range(n)):
        x[k],rem = divmod(prev*a[k][n]-sum(a[k][j]*x[j] for j in range(k+1,n)),a[k][k])
        assert rem==0
        if x[k]<=0:
            return 'boundary',None
    x.append(prev-sum(x))
    if x[-1]<=0:
        return 'boundary',None
    value = sum(m[base][i]*w for i,w in zip(ids,x))
    if 2*value>=(1-2*BAND)*prev:
        return 'safe',None
    if 2*value>=(-1-2*BAND)*prev:
        return 'unresolved',None
    return 'witness',[F(v,prev) for v in x]


def search(m):
    seen = 0
    for size in range(1,9):
        counts = dict.fromkeys(('curvature','boundary','safe'),0)
        for ids in combinations(range(len(m)),size):
            if seen>=LIMIT:
                print('limit',seen)
                return
            seen += 1
            tag,w = stationary(m,ids)
            if tag in counts:
                counts[tag] += 1
                continue
            print(size,*counts.values(),tag,*ids)
            if w:
                print('weights',*(f'{float(u):.13e}' for u in w))
                score = sum(m[i][j]*x*y for i,x in zip(ids,w) for j,y in zip(ids,w))
                print('score',f'{float(score/SCALE):.12e}')
            return
        print(size,*counts.values(),'complete')


if __name__=='__main__':
    pred,_ = read()
    m = matrix(gram(pred['both'])-gram(pred['main']))
    for row in m:
        print('row',*row)
    search(m)
