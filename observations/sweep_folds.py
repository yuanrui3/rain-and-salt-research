"""Tight comparison bounds under simultaneous fold and total quotas."""
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path
from hashlib import sha256
import runpy
import numpy as np
from sweep_assignment import minimize, crossing, interval
from balanced_sweep import losses, audit, ARMS, ORDERS, dependencies, recovered, continue_all, light_bank

ROOT = Path(__file__).resolve().parent
PLAN = '9b1c26dbeccf5a54062e70c18a03db4f94b3b47799ae9683a512479057b7b410'


def options(n):
    k,r = divmod(n,4)
    return [tuple(k+(i in extra) for i in range(4)) for extra in combinations(range(4),r)]


def matrices(sizes):
    assert sum(sizes)%4==0
    quota = sum(sizes)//4
    result = [m for m in product(*(options(n) for n in sizes))
              if all(sum(c)==quota for c in zip(*m,strict=True))]
    # Independent enumeration by columns. Each column has a fixed number of extras.
    extra = quota-sum(n//4 for n in sizes)
    columns = [tuple(n//4+(i in high) for i,n in enumerate(sizes))
               for high in combinations(range(len(sizes)),extra)]
    other = {tuple(zip(*cols,strict=True)) for cols in product(columns,repeat=4)
             if tuple(map(sum,zip(*cols,strict=True)))==tuple(sizes)}
    assert result and set(result)==other and len(result)==len(other)
    return result


def optimum(rows,q):
    """Fill the unused quota slots, then verify a dual bound without filler rows."""
    assert rows and sum(q)==len(rows) and min(q)>=0 and max(q)-min(q)<=1
    penalty = 1+sum(max(row)-min(row) for row in rows)
    fillers = [[penalty*int(j!=i) for j in range(4)] for i in range(4) if q[i]<max(q)]
    assignment,prices,value = minimize(rows+fillers)
    chosen = assignment[:len(rows)]
    assert tuple(chosen.count(i) for i in range(4))==q
    assert sum(row[k] for row,k in zip(rows,chosen,strict=True))==value
    row_min = [min(v-p for v,p in zip(row,prices,strict=True)) for row in rows]
    assert sum(row_min)+sum(p*k for p,k in zip(prices,q,strict=True))==value
    return value


def bounds(parts):
    sizes = tuple(map(len,parts))
    choices = matrices(sizes)
    ends = {}
    for i,part in enumerate(parts):
        for q in options(len(part)):
            ends[i,q] = (optimum(part,q),-optimum([[-v for v in row] for row in part],q))
    return {m:tuple(sum(ends[i,q][j] for i,q in enumerate(m)) for j in range(2)) for m in choices}


def compare(x,folds,scale,threshold,baseline):
    cost = [[round(Fraction.from_float(float(v))*scale) for v in row] for row in x]
    parts = [[row for row,k in zip(cost,folds,strict=True) if k==j] for j in range(4)]
    assert list(map(len,parts))==[45,42,39,38]
    span = bounds(parts)
    full = interval(x,scale)
    for y,z in zip(full,baseline,strict=True):
        assert abs(float(y)-z)<=(1e-16 if scale==10**18 else 1e-19)
    statuses = []
    for l,h in span.values():
        a,b = Fraction(l,len(x)*scale),Fraction(h,len(x)*scale)
        assert full[0]<=a<=b<=full[1]
        statuses.append(crossing(a,b,scale,threshold))
    lo = Fraction(min(l for l,h in span.values()),len(x)*scale)
    hi = Fraction(max(h for l,h in span.values()),len(x)*scale)
    ratio = (hi-lo)/(full[1]-full[0])
    return (len(span),*(statuses.count(s) for s in ('yes','no','uncertain')),
            f'{float(lo):.12e}',f'{float(hi):.12e}',f'{float(ratio):.9f}',crossing(lo,hi,scale,threshold))


def contrasts():
    assert __debug__ and sha256((ROOT/'SweepFoldsPlan.md').read_bytes()).hexdigest()==PLAN
    scores = audit((ROOT/'cross-clock.txt').read_text().splitlines())
    rows = (ROOT/'balanced-sweep.txt').read_text().splitlines()[1:]
    baseline = {tuple(r[:3]):(float(r[3]),float(r[5])) for r in map(str.split,rows)}
    packing = dependencies()
    weather,gate,ref,states = recovered(packing)
    design,folds,ref2,_,_ = packing.audit.study.inputs()
    np.testing.assert_array_equal(ref,ref2)
    np.testing.assert_array_equal(design[:,:,13:],states['coarse'])
    shade = runpy.run_path(str(ROOT.parent/'acquisition/study.py'))['shade']
    advance,material = packing.audit.POND.advance,packing.audit.SURFACE.material
    truth = light_bank(continue_all(ref,weather,advance),gate,material,shade,'byte','reference')[2]
    target = truth[:,0]-truth[:,1]
    inputs = {a:continue_all(states[a],weather,advance) for a in ARMS}
    for p in ('byte','raw'):
        values = {}
        for a in ARMS:
            bank = light_bank(inputs[a],np.tile(gate,(1,2)),material,shade,p,'neural')
            values[a] = losses(bank,target,{k:scores[p,a,k] for k in ORDERS})
        for a in ('main','scaled','coarse'):
            for i,(loss,d,t) in enumerate([('error',18,12),('squared_drift',21,18)]):
                x = values['both'][i]-values[a][i]
                yield p,a,loss,x,folds,10**d,Fraction(1,10**t),baseline[p,a,loss]


def main():
    for p,a,loss,x,folds,scale,threshold,previous in contrasts():
        if (p,a,loss)==('byte','main','error'):
            print('input control loss matrices yes no uncertain low high width_fraction reversal')
        print(p,a,loss,*compare(x,folds,scale,threshold,previous))


if __name__=='__main__':
    main()
