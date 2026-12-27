"""Enumerate every common transcript instead of optimizing transitions."""
from itertools import product
from fractions import Fraction
from math import isclose
from pathlib import Path
from anchor_phase import phase_codes


def support(values):
    return {tuple(x+e for x,e in zip(values,errors,strict=True))
            for errors in product((-1,0,1),repeat=len(values))}


def main():
    root = Path(__file__).parent
    effects = {}
    for line in (root/'anchor-action-v2.txt').read_text().splitlines():
        row = line.split()
        if row[0]=='case':
            key = row[1],int(row[2])
            effects[key] = []
        elif row[0]=='effect':
            effects[key].append(list(map(float,row[-3:])))
    lines = iter((root/'anchor-bias.txt').read_text().splitlines())
    for (mode,seed),radii in effects.items():
        label,m,p,a,b = next(lines).split()
        assert (label,m,int(p))==('case',mode,seed)
        q,_ = phase_codes(mode,seed)
        u,v = q[int(a)].tolist(),q[int(b)].tolist()
        ((i,j),) = [(i,j) for i,j in product(range(17),repeat=2) if i!=j and abs(u[i]-v[j])<=2]
        u.append(u[i])
        v.append(v[j])
        gap = [y-x for x,y in zip(u,v,strict=True)]
        assert next(lines).split()==['gap',*map(str,gap)]
        _,s,t = next(lines).split()
        assert gap[int(s)]!=gap[int(t)]
        sets = [set(range(x-1,x+2))&set(range(y-1,y+2)) for x,y in zip(u,v,strict=True)]
        assert all(sets)
        hist = {}
        for z in product(*sets):
            path = [(w-x,w-y) for x,y,w in zip(u,v,z,strict=True)]
            steps = [(abs(c-a),abs(d-b)) for (a,b),(c,d) in zip(path,path[1:])]
            hist[z] = max(max(pair) for pair in steps),sum(max(pair)>0 for pair in steps),sum(map(sum,steps))
        for limit in range(3):
            opt = min(((a,b) for r,a,b in hist.values() if r<=limit),default=None)
            line = next(lines).split()
            if opt is None:
                assert line==['limit',str(limit),'infeasible']
                continue
            assert line==['limit',str(limit),*map(str,opt)]
            x,y,z = [tuple(map(int,next(lines).split()[1:])) for _ in range(3)]
            assert hist[z][0]<=limit and hist[z][1:]==opt
            assert all(i+a==j+b==w for i,j,a,b,w in zip(u,v,x,y,z,strict=True))
        for k in range(1,6):
            assert support(u[-k:])&support(v[-k:])=={z[-k:] for z in hist}
        for n in (1,18):
            count = len({z[-n:] for z in hist})
            error = Fraction(count,2*3**n)
            assert next(lines).split()==['uniform',str(n),str(count),str(error)]
            for name,rr in zip(('add','half','dry','clear'),radii,strict=True):
                row = next(lines).split()
                assert row[0]==name
                for radius,x in zip(rr,map(float,row[1:]),strict=True):
                    assert isclose(2*float(error)*radius,x,abs_tol=float(error)*1.1e-12,rel_tol=1e-11)
    assert not list(lines)
    print('PASS complete transcript enumeration, exact probabilities and action losses')


if __name__=='__main__':
    main()
