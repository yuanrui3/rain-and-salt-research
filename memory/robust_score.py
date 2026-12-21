"""Apply the fixed smoothness study only after publication of its plan."""
from fractions import Fraction as F
from itertools import combinations
from robust import solve

RADII = (F(0), F(1,512))
SLOPES = (0,1,8,64)


def nights():
    from bound import arrivals, prior
    prior.controls()
    targets = prior.inputs()
    z = {s:arrivals(s) for s in (2,10)}
    assert prior.N==512
    for i in range(512):
        yield ([F(float(z[s][i,k])) for s in (2,10) for k in (0,1)],
               [F(float(targets[s][i,k,1]))-F(float(targets[s][i,k,0]))
                for s in (2,10) for k in (0,1)])


def verify(x,y,k,r,row):
    # Work directly on the exact fractions. The primal solver clears denominators.
    value,pairs,e = row
    def w(i,j):
        return max(0,abs(y[i]-y[j])-k*max(0,abs(x[i]-x[j])-2*r))
    flags = tuple((w(0,i)+w(j,h))/F(4) for i,j,h in ((1,2,3),(2,1,3),(3,1,2)))
    triangles = [(w(i,j)+w(i,h)+w(j,h))/F(8) for i,j,h in combinations(range(4),3)]
    assert flags==pairs and value==max(*flags,*triangles)==sum(e)/4
    assert min(e)>=0 and all(e[i]+e[j]>=w(i,j) for i,j in combinations(range(4),2))


def evaluate(data):
    data = list(data)
    n = len(data)
    results = {}
    for r in RADII:
        for k in SLOPES:
            rows = []
            for x,y in data:
                row = solve(x,y,k,r)
                verify(x,y,k,r,row)
                rows.append(row)
            losses = [v for v,p,e in rows]
            excess = [v-max(p) for v,p,e in rows]
            results[r,k] = (losses,(sum(losses)/n,sum(t>0 for t in losses),
                *(sum(p[j] for v,p,e in rows)/n for j in range(3)),
                sum(t>0 for t in excess),sum(excess)/n))
    for i in range(n):
        for r in RADII:
            vals = [results[r,k][0][i] for k in SLOPES]
            assert vals == sorted(vals,reverse=True)
        for k in SLOPES:
            assert results[RADII[0],k][0][i] <= results[RADII[1],k][0][i]
    return {key:row for key,(_,row) in results.items()}


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('enable assertions')
    records = evaluate(nights())
    print('radius slope joint positive step order diagonal triangle_count triangle_excess')
    for (r,k),row in records.items():
        print(r,k,*row)
