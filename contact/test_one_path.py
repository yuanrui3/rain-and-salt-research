"""Independent path reachability and panel counts with explicit signature projections."""
from itertools import combinations
from one_path import tables,route,optimize,Path


def intervals():
    states={(0,0,0)}
    seen={}
    for t in range(17):
        for x,l,u in states:
            seen.setdefault((-l,u),t)
        states={(x+z,min(l,x+z),max(u,x+z)) for x,l,u in states for z in (-1,0,1)}
    assert seen=={(a,b):len(route(a,b)) for a in range(17) for b in range(17) if len(route(a,b))<=16}
    return seen


def direct(rows,a,b):
    # Use an independent dynamic recursion. Robust sets must remain
    # separating after removing each possible site.
    cols=[]
    for r in rows:
        labels={}
        cols.append([labels.setdefault(tuple(r[j+1]-r[j] for j in range(i-a,i+b+1)),len(labels))
                     for i in range(111,144)])
    valid=[{()},set(),set()]
    for width in range(1,17):
        level=[set(),set(),set()]
        for sites in combinations(range(16),width):
            if width==1 or not any(sites[:k]+sites[k+1:] in valid[0] for k in range(width)):
                if len(set(zip(*(cols[j] for j in sites))))<33:
                    continue
            level[0].add(sites)
            for d in (1,2):
                if width>d and all(sites[:k]+sites[k+1:] in valid[d-1] for k in range(width)):
                    level[d].add(sites)
        yield width,level
        valid=level


def validate(root):
    rows=next(tables(root))[-1]
    results=optimize(rows)
    for (d,k),(ticks,a,b,sites) in results.items():
        offsets=[0]
        for z in route(a,b):
            offsets.append(offsets[-1]+z)
        assert len(sites)<=k and len(offsets)==ticks+1
        for lost in combinations(sites,d-1):
            assert len({tuple(rows[j][i+1+z]-rows[j][i+z] for j in sites if j not in lost for z in offsets)
                        for i in range(111,144)})==33
    # Exclude any cheaper solution. For a given tick limit and fault,
    # checking the largest still-impossible budget covers all smaller ones.
    for (a,b),t in intervals().items():
        limits=[max([k for k in range(1,17) if results.get((d,k),(17,))[0]>t],default=0) for d in (1,2,3)]
        for k,sets in direct(rows,a,b):
            assert all(not sets[j] for j in range(3) if limits[j]==k)
            if k>=max(limits):
                break
    seen=set()
    for line in Path(__file__).with_name('OnePath.md').read_text().splitlines():
        if not line.startswith(('| None |','| Lost |','| Wrong |')):
            continue
        fault,span,cost,direction,panel=[s.strip() for s in line.split('|')[1:-1]]
        d={'None':1,'Lost':2,'Wrong':3}[fault]
        bounds=list(map(int,span.split('–')))
        for k in range(bounds[0],bounds[-1]+1):
            assert (d,k) not in seen
            seen.add((d,k))
            if cost=='Unavailable':
                assert (d,k) not in results
            else:
                ticks,a,b,sites=results[d,k]
                assert int(cost)==ticks and tuple(map(int,panel.split(',')))==sites
                assert route(a,b)==({'Up':1,'Down':-1,'–':0}[direction],)*ticks
    assert len(seen)==48 and len(results)==42
    for d in (1,2,3):
        costs=[results.get((d,k),(17,))[0] for k in range(1,17)]
        assert costs==sorted(costs,reverse=True)
    assert results[2,6][0]==2
    print('PASS',len(results),'feasible budgets and all lower bounds')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    validate(Path(__file__).resolve().parents[1])
