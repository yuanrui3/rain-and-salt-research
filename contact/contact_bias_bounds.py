"""Bounds without limiting the alternative surface history to the fixture list."""
from hashlib import sha256
from pathlib import Path
from contact_read import records

PLAN = '226b0ac6fe1547e2ac1fda04ba918c77f3d89353be31086d7c6d6d42fb6458c0'
ROOT = Path(__file__).resolve().parent


def bounds(values,r,group,question):
    assert group in ('channel','reset') and question in ('given','shared')
    assert type(r) is int and 0<=r<=10
    assert len(values)==13 and all(type(x) is int for x in values) and not any(values[:6])
    multiplier = 2 if question=='given' else 4
    residual = multiplier*r
    bias = multiplier*(10-r)
    if group=='channel':
        bias = min(bias,residual)
    low,high = min(values[6:]),max(values[6:])
    peak = max(abs(low),abs(high))
    half = (high-low+1)//2
    return max(0,half-residual,peak-bias-residual),peak+bias+residual


def study():
    data = records()
    for name,(_,views) in data.items():
        rows = views['levels']
        channels = [[a[j+2]-a[j] for a in rows] for j in (0,1)]
        for question in ('given','shared'):
            for group in ('channel','reset'):
                for r in range(11):
                    spans = [bounds(v,r,group,question) for v in channels]
                    l,h = map(max,zip(*spans,strict=True))
                    decision = 'above' if l>10 else 'within' if h<=10 else 'ambiguous'
                    yield name,question,group,r,l,h,decision


if __name__=='__main__':
    assert __debug__ and sha256((ROOT/'ContactBiasBoundsPlan.md').read_bytes()).hexdigest()==PLAN
    print('case question group residual minimum maximum status')
    for row in study():
        print(*row)
