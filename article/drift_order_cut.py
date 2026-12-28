"""One deterministic rounding threshold across all inputs."""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from drift_order_round import SCALE, enclose, model, get_fields, HERE

PLAN = 'b4a9188257a99af8effc95bdc5959bb828e3c9f712de2bfff7ff08ae1ce8d621'


def sweep(values,g):
    change = Counter()
    y = []
    events = []
    for i,x in enumerate(values):
        a,_,b = enclose(x)
        y.append(b)
        if a!=b:
            t = (F(x)*SCALE-a)/(b-a)
            assert 0<t<1
            events.append((t,i,a))
    adj = [[] for _ in y]
    start = 0
    for (i,j),v in g.items():
        start += v*y[i]*y[j]
        adj[i].append((j,v))
        if i!=j:
            adj[j].append((i,v))
    change[F(0)] = start
    for t,i,a in sorted(events):
        change[t] += (a-y[i])*sum(v*(a+y[i] if i==j else y[j]) for j,v in adj[i])
        y[i] = a
    return change


def combine(items):
    out = Counter()
    for item in items:
        out.update(item)
    return out


def curve(events):
    value = 0
    out = {}
    for t in sorted(events):
        value += events[t]
        out[t] = value
    return out


def summary(events):
    data = curve(events)
    left = list(data)
    right = left[1:]+[F(1)]
    low = min(data,key=data.get)
    high = max(data,key=data.get)
    negative = [b-a for a,b in zip(left,right,strict=True) if data[a]<0]
    half = data[max(t for t in data if t<=F(1,2))]
    return (len(data),data[low],low,data[high],high,half,data[0],data[left[-1]],
            len(negative),sum(negative,F(0)))


def main():
    assert __debug__ and sha256((HERE/'DriftOrderCutPlan.md').read_bytes()).hexdigest()==PLAN
    fields,_,arms = get_fields(True)
    table,rows,g = model(fields,arms)
    parts = [combine(sweep([float(x[s,c]) for x in table],g) for s in range(16))
             for c in range(4)]
    print('group intervals min first_min max first_max half up down negative length')
    print('rough',*summary(parts[3]))
    print('normal',*summary(combine(parts[:3])))
    dims = [curve(p).values() for p in parts[:3]]
    print('separate',sum(map(min,dims)),sum(map(max,dims)))


if __name__=='__main__':
    main()
