"""Exact equal-capacity assignment with four columns and integer costs."""
from itertools import permutations
from fractions import Fraction


def edges(cost,assignment):
    best = {}
    for k,(r,i) in enumerate(zip(cost,assignment,strict=True)):
        for j in range(4):
            if i!=j:
                candidate = r[j]-r[i],k
                if (i,j) not in best or candidate<best[i,j]:
                    best[i,j] = candidate
    return best


def certify(cost,assignment,price,value):
    """Check capacity and a matching dual bound without the search routine."""
    assert len(cost)==len(assignment)>0 and len(price)==4
    assert all(type(x) is int for row in cost for x in row)
    assert all(type(x) is int for x in (*price,*assignment,value))
    assert all(assignment.count(j)*4==len(cost) for j in range(4))
    assert all(len(r)==4 for r in cost)
    assert sum(r[k] for r,k in zip(cost,assignment,strict=True))==value
    lower = sum(min(v-w for v,w in zip(row,price,strict=True)) for row in cost)
    assert lower+(len(cost)//4)*sum(price)==value


def minimize(cost):
    assert len(cost)>0 and len(cost)%4==0 and all(len(row)==4 for row in cost)
    assert all(type(x) is int for row in cost for x in row)
    a = [k%4 for k in range(len(cost))]
    cycles = [list(zip(p,p[1:]+p[:1],strict=True))
              for n in (2,3,4) for p in permutations(range(4),n) if p[0]==min(p)]
    while True:
        graph = edges(cost,a)
        gain,path = min((sum(graph[e][0] for e in cycle),cycle) for cycle in cycles)
        if gain>=0:
            break
        for i,j in path:
            a[graph[i,j][1]] = j
    price = [0]*4
    for _ in range(3):
        for (i,j),(d,_) in graph.items():
            price[j] = min(price[j],price[i]+d)
    value = sum(row[i] for row,i in zip(cost,a,strict=True))
    certify(cost,a,price,value)
    return a,price,value


def interval(rows,scale):
    n = len(rows)
    costs = [[round(Fraction.from_float(float(v))*scale) for v in r] for r in rows]
    low = minimize(costs)[2]
    high = -minimize([[-v for v in r] for r in costs])[2]
    assert 4*low<=sum(map(sum,costs))<=4*high
    return Fraction(low,n*scale),Fraction(high,n*scale)


def crossing(lo,hi,scale,threshold):
    radius = Fraction(1,2*scale)
    if lo+radius < -threshold and hi-radius > threshold:
        return 'yes'
    if lo-radius >= -threshold or hi+radius <= threshold:
        return 'no'
    return 'uncertain'
