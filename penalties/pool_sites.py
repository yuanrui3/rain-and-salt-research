"""Exact extrema over zero or one missing reading in each storm pair."""
from fractions import Fraction as Q
from math import sqrt
from itertools import accumulate
from joint_sites import search,CASES


def integers(details,tag,c):
    arrays=[details[m,tag,c][0] for m in ('main','both')]
    scale=max(float(x).as_integer_ratio()[1] for a in arrays for x in a.flat)
    def code(x):
        a,b=float(x).as_integer_ratio()
        return a*(scale//b)
    return scale,[[[code(v) for v in row] for row in a] for a in arrays]


def envelope(rows,scale):
    # Begin with a maximum entry omitted from each row. Restoring an
    # entire row adds exactly this entry. At fixed count take the smallest.
    missing=[max(r) for r in rows]
    base=sum(map(sum,rows))-sum(missing)
    order=sorted(range(len(rows)),key=missing.__getitem__)
    sums=accumulate((missing[i] for i in order),initial=base)
    scores=[Q(v,(len(rows)*(len(rows[0])-1)+n)*scale) for n,v in enumerate(sums)]
    m=scores.index(min(scores))
    full=set(order[:m])
    omitted=[None if i in full else row.index(missing[i]) for i,row in enumerate(rows)]
    return scores,omitted


def compare(data,panel):
    scale,(a,b)=data
    arrays=[[[v[j]-u[j] for j in panel] for u,v in zip(a,b)]]
    arrays.extend([[[-row[j] for j in panel] for row in arm] for arm in (a,b)])
    curves=[]
    for rows in arrays:
        curve,omit=envelope(rows,scale)
        if not curves:
            witness=omit
        curves.append(curve)
    delta,x,y=map(min,curves)
    # Test delta > 10^-9 (sqrt(-x) + sqrt(-y)) without rounding.
    r=delta**2*10**18+x+y
    status='negative' if delta<0 else 'zero' if delta==0 else (
        'pass' if r>0 and r*r>4*x*y else 'weak')
    def rms(arm):
        total=sum(row[j] for row,k in zip(arm,witness) for i,j in enumerate(panel) if i!=k)
        return sqrt(Q(total,scale*(len(a)*(len(panel)-1)+witness.count(None))))
    return status,delta,rms(b)-rms(a),witness,curves


def study(root,details):
    inputs=[integers(details,*case) for case in CASES]
    for phases in ((100,),(100,101,102,103)):
        k,_,winners=list(search(root,details,phases))[-1]
        assert (k,len(winners)) in ((7,102),(8,16))
        yield k,{panel:[compare(data,panel) for data in inputs] for panel in winners}
