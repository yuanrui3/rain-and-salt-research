"""Trace opposite-order support to the template and the calibration assumption."""
from itertools import product
import numpy as np
from rank_component import bank,first_gap
from rank_transfer import boxes,intersects,feasible
from rank_gain_check import byte,U,invert
from rank_unknown import propagate,sweep
from rank_observer import exact,witness


def envelope(regions):
    return tuple((min(row[p][0] for row in regions),max(row[p][1] for row in regions))
                 for p in range(7))


def main():
    values = bank()
    regions = {k:boxes(x) for k,x in values.items()}
    bounds = {k:envelope(v) for k,v in regions.items()}
    for m,n in product(range(2),repeat=2):
        print('source',m,'normal',n,'roughness',1-n)
        results = {name:set() for name in ('nominal','unit','known','unknown')}
        uncovered = set()
        first = None
        for h,i in product(range(2),range(240)):
            key = m,m,h,i
            x = values[key]
            ids = range(i%3,240,3)
            own = [j for j in ids if intersects(bounds[key],bounds[n,1-n,h,j])]
            own_regions = [r for j in own for r in regions[n,1-n,h,j]]
            if first_gap(regions[key],own_regions) is not None:
                uncovered.add((h,i))
            for j in ids:
                other = n,1-n,1-h,j
                if not intersects(bounds[key],bounds[other]):
                    continue
                y = values[other]
                match = propagate(x,y)
                cells = any(intersects(a,b) for a in regions[key] for b in regions[other])
                assert cells==sweep(x,y)==bool(match)
                if not match:
                    continue
                witness(x,y,*match)
                pair = h,i,j
                results['unknown'].add(pair)
                shared = exact(np.array(x),np.array(y))
                endpoint = all(byte(U*max(a,c))<=byte(U*min(b,d))
                               for (a,b),(c,d) in zip(x,y,strict=True))
                assert bool(shared)==bool(invert(x,y) or endpoint)
                if shared:
                    results['known'].add(pair)
                if all(byte(max(a,c))<=byte(min(b,d)) for (a,b),(c,d) in zip(x,y,strict=True)):
                    results['unit'].add(pair)
                if all(byte((a+b)/2)==byte((c+d)/2) for (a,b),(c,d) in zip(x,y,strict=True)):
                    results['nominal'].add(pair)
                g,t = match
                v = tuple(max(byte(g*a),byte(t*c)) for (a,b),(c,d) in zip(x,y,strict=True))
                assert feasible(x,v) and feasible(y,v)
                k = next(k for k in own if feasible(values[n,1-n,h,k],v))
                if first is None:
                    first = h,i,j,k,g,t,*v
        assert results['nominal']<=results['unit']<=results['known']<=results['unknown']
        for name,rows in results.items():
            actual = {(h,i) for h,i,j in rows}
            print(name,len(rows),len(actual),len({(1-h,j) for h,i,j in rows}),
                  len({i//3%16 for h,i,j in rows}),len({j//3%16 for h,i,j in rows}))
        unknown = results['unknown']
        assert len(actual)==([76,80][m] if n==0 else 0)
        if n==0:
            assert {(1-h,j) for h,i,j in unknown}=={(1,222)}
            assert (222//48,222//3%16,222%3)==(4,10,0)
        print('uncovered',len(uncovered),'overlap',len(actual&uncovered),'either',len(actual|uncovered))
        if first:
            survivors = [len({(h,i) for h,i,j in unknown if j//3%16!=s}) for s in range(16)]
            print('survivors',*survivors)
            print('drop',len(actual)-min(survivors),'surfaces',
                  *[s for s,v in enumerate(survivors) if v==min(survivors)])
            print('tie',*first)


if __name__=='__main__':
    main()
