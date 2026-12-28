"""Direct cell contrasts at every breakpoint, without a quadratic matrix."""
from fractions import Fraction as F
import numpy as np
from drift_order_cut import sweep, combine, curve, summary, model, get_fields, HERE
from drift_order_round import direct, enclose, SCALE


def oracle(values,rows):
    breaks = {F(0)}
    info = []
    for x in values:
        lo,_,hi = enclose(x)
        t = (F(x)-F(lo,SCALE))/F(hi-lo,SCALE) if hi>lo else F(0)
        breaks.add(t)
        info.append((lo,hi,t))
    thresholds = sorted(breaks)
    rank = {t:i for i,t in enumerate(thresholds)}
    lo,hi,loc = map(np.array,zip(*[(a,b,rank[t]) for a,b,t in info]))
    y = np.where(np.arange(len(rank))[:,None]<loc,hi,lo)
    sign = np.array([s for s,_ in rows])
    a,b,c,d = np.array([row for s,row in rows]).T
    diff = (y[:,c]-y[:,a])-(y[:,d]-y[:,b])
    assert int(abs(diff).max())**2*len(rows)<2**63
    scores = (diff*diff)@sign
    result = dict(zip(thresholds,map(int,scores),strict=True))
    return {t:result[t]-(result[thresholds[i-1]] if i else 0)
            for i,t in enumerate(thresholds)}


toy = [1+2**-11,-1-2**-11,0.]
rows = [(1,(0,1,2,2))]
g = {(0,0):1,(1,1):1,(0,1):-2}
assert sweep(toy,g)==oracle(toy,rows)
assert list(curve(sweep(toy,g)))==[0,F(1,2)]
assert summary(sweep(toy,g))[5]==direct(rows,[enclose(x)[0] for x in toy])
fields,_,arms = get_fields(True)
table,rows,g = model(fields,arms)
lines = (HERE/'drift-order-cut.txt').read_text().splitlines()
parts = []
for c in range(4):
    group = []
    for j in range(16):
        values = [float(x[j,c]) for x in table]
        oracle_events = oracle(values,rows)
        assert dict(sweep(values,g))==oracle_events
        group.append(oracle_events)
    parts.append(combine(group))
for line,channels in zip(lines[1:3],[(3,),(0,1,2)],strict=True):
    events = combine(parts[c] for c in channels)
    n,low,left,high,right,half,up,down,negative,length = map(F,line.split()[1:])
    assert len(events)==n and length==negative==0
    cum = 0
    for t in sorted(events):
        cum += events[t]
        assert low<=cum<=high and cum>0
        if t<left:
            assert low<cum
        if t<right:
            assert high>cum
    for t,expected in [(left,low),(right,high),(F(1,2),half),(F(0),up),(F(1),down)]:
        total = 0
        for c in channels:
            for j in range(16):
                y = []
                for v in table:
                    x = float(v[j,c])
                    a,_,b = enclose(x)
                    y.append(b if F(x)*SCALE>a+t*(b-a) else a)
                total += direct(rows,y)
        assert total==expected
nearest = (HERE/'drift-order-round.txt').read_text().splitlines()
for i in (1,2):
    assert int(nearest[i+1].split()[3])==int(lines[i].split()[6])
assert [sum(f(curve(p).values()) for p in parts[:3]) for f in [min,max]]==list(map(int,lines[-1].split()[1:]))
