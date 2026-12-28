"""How often can rowwise extrema be completed at exact column quotas?"""
from hashlib import sha256
from fractions import Fraction
from itertools import combinations
from sweep_folds import contrasts,bounds,ROOT

PLAN = '5586d33411d1195a9cfbd6707c8b27762bc4a3f0e70046deceeea466bd626116'


def feasible(rows,q,extreme):
    # Capacitated matching condition over the 15 nonempty subsets of orders.
    assert sum(q)==len(rows)
    choices = [{i for i,x in enumerate(row) if x==extreme(row)} for row in rows]
    for n in range(1,5):
        for subset in combinations(range(4),n):
            total = sum(q[j] for j in subset)
            if sum(c.issubset(subset) for c in choices)>total:
                return False
    return True


def analyze(x,folds,scale,prior):
    parts = [[] for _ in range(4)]
    for row,f in zip(x,folds,strict=True):
        parts[f].append([round(Fraction.from_float(float(v))*scale) for v in row])
    flat = [sum(min(row)==max(row) for row in part) for part in parts]
    any_choices = all(len(part)-n<=len(part)//4 for part,n in zip(parts,flat,strict=True))
    matrix = bounds(parts)
    ok = {}
    for j,extreme in enumerate((min,max)):
        end = sum(extreme(row) for part in parts for row in part)
        actual = extreme(v[j] for v in matrix.values())
        assert abs(actual/(scale*len(x))-prior[j])<=(1e-16 if scale==10**18 else 1e-19)
        cache = {}
        ok[j] = set()
        for m,values in matrix.items():
            for i,q in enumerate(m):
                if (i,q) not in cache:
                    cache[i,q] = feasible(parts[i],q,extreme)
            possible = all(cache[i,q] for i,q in enumerate(m))
            assert possible==(values[j]==end)
            if possible:
                ok[j].add(m)
        ok['end',j] = f'{end/(scale*len(x)):.12e}'
    shared = len(ok[0]&ok[1])
    assert not any_choices or shared==len(matrix)
    return (*flat,sum(flat),ok['end',0],ok['end',1],len(ok[0]),len(ok[1]),shared,int(any_choices))


if __name__=='__main__':
    assert __debug__ and sha256((ROOT/'SweepSlackPlan.md').read_bytes()).hexdigest()==PLAN
    old = (ROOT/'sweep-folds.txt').read_text().splitlines()[2:]
    for i,(data,line) in enumerate(zip(contrasts(),old,strict=True)):
        p,a,loss,x,folds,scale,_,_ = data
        if i==0:
            print('input control loss flat0 flat1 flat2 flat3 flat_total free_min free_max attain_low attain_high attain_both arbitrary')
        v = line.split()
        assert v[:3]==[p,a,loss]
        print(p,a,loss,*analyze(x,folds,scale,list(map(float,v[7:9]))))
