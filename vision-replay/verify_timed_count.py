"""Elementary transition counts, group totals, sign test and saved-table replay."""
from fractions import Fraction as F
from itertools import product
from io import StringIO
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from timed_count import compare,render


def elementary(w,gaps,d):
    a,b=1,1
    for bit,n in zip(w,(0,)+gaps):
        for _ in range(n):
            a,b=(d-1)*a+b,a+(d-1)*b
        if bit:
            b*=3
        else:
            a*=3
    return a,b


def verify(gaps,d):
    mass,(_,count,order),changed,prob,metrics=compare(gaps,d)
    states={w:elementary(w,gaps,d) for w in product((0,1),repeat=4)}
    denom=512*d**sum(gaps)
    for w,(a,b) in states.items():
        assert mass[w]==(F(a,denom),F(b,denom))
        group=[v for u,v in states.items() if u[3]==w[3] and sum(u)==sum(w)]
        assert order[w]==F(b,a+b)
        assert count[w]==F(sum(y for _,y in group),sum(x+y for x,y in group))
    # Exploratory derivation. Use exact signs, including the asymmetric tie case.
    r,t,u=(F(d-2,d)**n for n in gaps)
    sign=(1-u)*(4-r)-(4*u-1)*t*(1-r)
    assert (sign<=0)==bool(changed)
    assert (sign<0)==(metrics[3]>metrics[4])
    v=(1,0,0,1)
    assert (sign==0)==(order[v]==F(1,2))
    if changed:
        assert prob>0
    return changed,prob,metrics,order[v],count[v]


def boundary():
    # Off-grid equality witness by summing trajectories, without the recursion.
    from math import prod
    r,t,u=F(1,2),F(1,2),F(5,6)
    assert (1-u)*(4-r)==(4*u-1)*t*(1-r)
    states=list(product((0,1),repeat=4))
    weight={x:prod((1+c if a==b else 1-c)/2
                   for a,b,c in zip(x,x[1:],(r,t,u)))/2 for x in states}
    assert sum(weight.values())==1
    margin={w:sum((2*x[3]-1)*weight[x]*3**sum(a==b for a,b in zip(w,x))
                  for x in states)/256 for w in states}
    pooled={w:sum(margin[z] for z in states if z[3]==w[3] and sum(z)==sum(w))
            for w in states}
    assert margin[1,0,0,1]==margin[0,1,1,0]==0
    assert {w for w in states if (margin[w]>=0)!=(pooled[w]>=0)}=={(0,1,1,0)}


def check():
    boundary()
    out=StringIO()
    render(out)
    assert len(out.getvalue().splitlines())==173
    for d,support in ((25,(4,5,6)),(100,(4,5,6)),(50,(4,5,6)),(20,(4,5,6)),(25,(1,5,20,100))):
        rows={g:verify(g,d) for g in product(support,repeat=3)}
        found=[g for g,row in rows.items() if row[0]]
        gain=[row[2][1] for row in rows.values()]
        print(d,support,len(found),'of',len(rows),'ties',sum(any(row[2][5:]) for row in rows.values()),
              'Brier gain',float(min(gain)),float(max(gain)))
        if found:
            w,p,m,a,b=rows[found[0]]
            print('first',found[0],w,p,'errors',*map(float,m[2:5]),'1001',float(a),float(b))
    path=ROOT/'TimedCount.csv'
    assert path.read_bytes()==out.getvalue().encode()
    print('PASS 172 schedules, 2752 elementary likelihoods and conditional votes')


if __name__=='__main__':
    assert __debug__ and not sys.argv[1:]
    check()
