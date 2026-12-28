"""Test the effect of the last rounding step only."""
from fractions import Fraction as F
from hashlib import sha256
from sweep_folds import ROOT, bounds, contrasts
from sweep_slack import feasible

PLAN = '45baf715fe2ebfc8082a448eaa62fec0cae07df5187dd4bc70f64d5623fb16dd'


def exact(x,folds,unit,tol):
    rows = [[F.from_float(float(v)) for v in row] for row in x]
    scale = max(y.denominator for row in rows for y in row)
    raw,rounded = [[] for _ in range(4)],[[] for _ in range(4)]
    for row,k in zip(rows,folds,strict=True):
        a = [int(y*scale) for y in row]
        b = [round(y*unit) for y in row]
        for i,y in enumerate(row):
            assert F(a[i],scale)==y and abs(F(b[i],unit)-y)<=F(1,2*unit)
        for op in (min,max):
            assert all(b[j]==op(b) for j in range(4) if a[j]==op(a))
        raw[k].append(a)
        rounded[k].append(b)
    u,v = bounds(raw),bounds(rounded)
    assert u.keys()==v.keys() and len(u)==48
    def sign(y):
        return int(y>tol)-int(y< -tol)
    changes = 0
    for m in u:
        for i in range(2):
            y,z = F(u[m][i],scale*len(x)),F(v[m][i],unit*len(x))
            assert abs(y-z)<=F(1,2*unit)
            changes += sign(y)!=sign(z)
    good = []
    for j,op in enumerate((min,max)):
        target = sum(op(row) for part in raw for row in part)
        winners = {m for m,ends in u.items() if ends[j]==target}
        assert winners=={m for m in u if all(feasible(part,q,op) for part,q in zip(raw,m,strict=True))}
        good.append(winners)
    def flat(parts):
        return sum(min(row)==max(row) for part in parts for row in part)
    return flat(raw),flat(rounded),len(good[0]),len(good[1]),len(good[0]&good[1]),changes


if __name__=='__main__':
    assert __debug__ and sha256((ROOT/'SweepExactPlan.md').read_bytes()).hexdigest()==PLAN
    for p,a,loss,x,f,s,t,_ in contrasts():
        if (p,a,loss)==('byte','main','error'):
            print('input control loss flat_binary flat_rounded low high both sign_changes')
        print(p,a,loss,*exact(x,f,s,t))
