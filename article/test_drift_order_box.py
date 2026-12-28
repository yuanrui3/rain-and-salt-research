"""Replay the box proof as a partition of endpoint intervals."""
from fractions import Fraction as F
from itertools import accumulate
from drift_order_box import classify, search, increments, get_fields, GRID, HERE, constants
from drift_order_steps import score


def audit(a,k,label,trace):
    ids = [i for i in range(len(a)) if any(a[j][i] for j in range(len(a)))]
    h = {(i,j):a[t][u] for i,t in enumerate(ids) for j,u in enumerate(ids) if a[t][u]}
    rows = [[(j,v) for (t,j),v in h.items() if i==t] for i in range(len(ids))]
    todo = [[(F(GRID-k),F(GRID+k))]*len(ids)]
    for moves,action in trace:
        box = todo.pop()
        for i,side in moves:
            assert side in (-1,1) and box[i][0]<box[i][1]
            # Moving away from selected endpoint never decreases the objective.
            lower = sum(min(-side*v*l,-side*v*u) for j,v in rows[i]
                        for l,u in [box[j]])
            assert lower>=0
            point = box[i][int(side==1)]
            box[i] = point,point
        if action=='positive':
            # Twice the center and twice the half width.
            z = [l+u for l,u in box]
            w = [u-l for l,u in box]
            center = sum(v*z[i]*z[j] for (i,j),v in h.items())
            first = sum(2*w[i]*abs(sum(z[j]*v for j,v in row))
                        for i,row in enumerate(rows) if w[i])
            second = sum(abs(v)*w[i]*w[j] for (i,j),v in h.items() if w[i] and w[j])
            assert center>first+second
        elif action=='negative':
            assert label=='negative'
            return
        else:
            assert isinstance(action,int)
            l,u = box[action]
            assert u>l and u-l==max(b-a for a,b in box)
            mid = (l+u)/2
            for interval in [(mid,u),(l,mid)]:
                sub = box.copy()
                sub[action] = interval
                todo.append(sub)
    assert label=='positive' and not todo


def replay(v,k):
    assert len(v)==255 and sum(v)==255*GRID and min(v)>0
    assert max(abs(t-GRID) for t in v)<=k
    values = list(accumulate((F(t,255*GRID) for t in v),initial=F(0)))
    assert values[-1]==1 and score(arms,values.__getitem__)<0


# A weak sign including zero at a corner and a positive definite
# example whose root bound fails. The zero matrix cannot prove a sign.
for toy,k in [([[3,-1],[-1,3]],5000),([[10,-9],[-9,10]],5000)]:
    state,proof,_ = classify(toy,k)
    audit(toy,k,state,proof)
    assert state=='positive'
    assert (len(proof)>1)==(toy[0][0]==10)
assert classify(toy,k,1)[0]=='unknown'
assert classify([[0]],k)[0]=='unknown'
arms = get_fields(True)[2]
a,_ = increments(arms)
assert sum(any(row) for row in a)==42
lo,hi = 1059,1222
replay([GRID+hi*x for x in constants(a)[-1]],hi)
lines = ['active 42 unused 213']
for k,label,trace,v in search(a):
    assert lo<k<hi and 1<=len(trace)<=4095
    audit(a,k,label,trace)
    if label=='positive':
        lo = k
    else:
        replay(v,k)
        hi = k
    lines.append(f'radius {k} {label} nodes {len(trace)} root_fixed {len(trace[0][0])}')
assert (lo,hi)==(1196,1197)
lines.append('safe 1196 negative 1197 unresolved 0')
assert lines==(HERE/'drift-order-box.txt').read_text().splitlines()
