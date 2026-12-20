"""Synthetic interval stress test for the convex, nonincreasing fit."""
from itertools import product, combinations
from fractions import Fraction as F


def solve(t,intervals):
    lower, upper = zip(*intervals)
    gaps = [lower[i]-upper[j] for i in range(len(t)) for j in range(i+1)]
    for j,i,k in combinations(range(len(t)),3):
        chord = upper[j]+(upper[k]-upper[j])*F(t[i]-t[j],t[k]-t[j])
        gaps.append(lower[i]-chord)
    d = max(F(0),max(gaps)/2)
    # Build the minorant via supporting lines. Only nonpositive slopes matter.
    slopes = {F(0)} | {F(upper[j]-upper[i],t[j]-t[i])
                       for i,j in combinations(range(len(t)),2) if upper[j]<upper[i]}
    lines = [(m,min(y-m*x for x,y in zip(t,upper))) for m in slopes]
    curve = [d+max(m*x+b for m,b in lines) for x in t]
    assert all(l-d <= y <= u+d for (l,u),y in zip(intervals,curve))
    rates = [(curve[j]-curve[j-1])/(t[j]-t[j-1]) for j in range(1,len(t))]
    assert rates==sorted(rates) and rates[-1]<=0
    return d


def main():
    count = 0
    intervals = [(F(v)-w,F(v)+w) for v in (0,1,2) for w in (0,F(1,2))]
    for t in ((0,1,2,3),(0,1,5,10)):
        for bounds in product(intervals,repeat=4):
            d = solve(t,bounds)
            assert solve(t[::2],bounds[::2]) <= d
            count += 1
    print('PASS',count,'interval series and supporting-line checks')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    main()
