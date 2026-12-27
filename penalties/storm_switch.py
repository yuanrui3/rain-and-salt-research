"""Minimum departures from one default site omission for a strict reversal."""
from fractions import Fraction as F
from math import sqrt
from storm_sites import PANEL


def solve(x,y):
    def totals(m):
        return [{j:sum(F(float(row[i])) for i in PANEL if i!=j) for j in PANEL} for row in m]
    a,b=totals(x),totals(y)
    n=len(a)
    delta=[{j:v[j]-u[j] for j in PANEL} for u,v in zip(a,b)]
    best=[min(PANEL,key=t.get) for t in delta]
    for site in PANEL:
        gains=[d[site]-d[j] for d,j in zip(delta,best)]
        order=sorted(range(n),key=lambda i:-gains[i])
        balance=sum(d[site] for d in delta)
        assert balance>0
        switches=[]
        for i in order:
            if balance-gains[i]<0:
                break
            balance-=gains[i]
            switches.append((i,best[i]))
        else:
            yield site,None,None,None
            continue
        def stats(changes):
            use=dict(changes)
            p,q=[sum(t[use.get(i,site)] for i,t in enumerate(field))/(5*n) for field in (a,b)]
            return q-p,sqrt(q)-sqrt(p)
        before=stats(switches)
        switches.append((i,best[i]))
        after=stats(switches)
        assert before[0]>=0>after[0]
        yield site,switches,before,after
