"""Small conflicting subfamilies for bounded integer reading paths."""
from itertools import combinations,product
from gap_family import propagate,verify,support


def extract(rows,n,r,d):
    path,reason = propagate(rows,n,r,d)
    if path is not None:
        return ()
    kind,i,j = reason
    if kind=='point':
        key = lambda x:x[i]
        keep = [min(rows,key=key),max(rows,key=key)]
    elif kind=='step':
        key = lambda x:x[j]-x[i]
        keep = [min(rows,key=key),max(rows,key=key)]
    else:
        start,end = (max,min) if kind=='lower' else (min,max)
        keep = [start(rows,key=lambda x:x[i]),end(rows,key=lambda x:x[j])]
        for k in range(i,j):
            keep.append(start(rows,key=lambda x:x[k+1]-x[k]))
    out = tuple(dict.fromkeys(keep))
    assert len(out)<=len(rows[0])+1
    verify(out,n,r,d,reason)
    return out


def finite():
    strings = list(product(range(3),repeat=2))
    for r,d in product(range(3),repeat=2):
        sets = {x:set(support(x,2,r,d)) for x in strings}
        def empty(rows):
            return not set.intersection(*(sets[x] for x in rows))
        tested = bad = largest = extra = 0
        for m in range(1,10):
            for rows in combinations(strings,m):
                tested += 1
                group = extract(rows,2,r,d)
                assert bool(group)==empty(rows)
                if group:
                    assert empty(group)
                    bad += 1
                    best = next(k for k in range(1,m+1) if any(empty(x) for x in combinations(rows,k)))
                    assert best<=len(group)<=3
                    largest = max(largest,best)
                    extra += best<len(group)
        print('small',r,d,tested,bad,largest,extra)


def signals(t,revised):
    r,d = 2*t,t
    relax = t-2 if revised else 0
    a = (3*r,)+(3*r-relax,)*(t-1)
    b = (r+relax,)*(t-1)+(r,)
    return [a,b]+[tuple(2*r+(d+1)*(i>=k) for i in range(t)) for k in range(1,t)]


def literal(rows,n,r,d):
    last = {}
    for col in zip(*rows,strict=True):
        states = {}
        for y in range(n+1):
            errors = tuple(y-x for x in col)
            if max(map(abs,errors))>r:
                continue
            if not last or any(all(abs(a-b)<=d for a,b in zip(errors,old,strict=True))
                               for old in last.values()):
                states[y] = errors
        if not states:
            return False
        last = states
    return True


def check(t,revised):
    r,d,n = 2*t,t,8*t
    rows = signals(t,revised)
    group = extract(rows,n,r,d)
    assert len(group)==(t+1 if revised else 3)
    if t<=3:
        assert not literal(rows,n,r,d)
    passed = 0
    for k in range(t+1):
        kept = rows[:k]+rows[k+1:]
        valid = propagate(kept,n,r,d)[0] is not None
        if t<=3:
            assert literal(kept,n,r,d)==valid
        passed += valid
        if revised:
            assert valid
            # Index 0 removes the high row, 1 the low, k>=2 the jump into k-1.
            cut = 0 if k==0 else t if k==1 else k-1
            witness = [2*r+i-(t-1)*(i>=cut) for i in range(t)]
            assert min(witness)>=0 and max(witness)<=n
            for row in kept:
                e = [x-y for x,y in zip(witness,row,strict=True)]
                assert max(map(abs,e))<=r and max(abs(x-y) for x,y in zip(e,e[1:]))<=d
    return passed


def main():
    print('small R D families rejected maximum_minimum nonminimal_extractions')
    finite()
    print('length original_deletions_feasible revised_deletions_feasible total')
    for t in range(2,65):
        a,b = check(t,False),check(t,True)
        print(t,a,b,t+1)


if __name__=='__main__':
    main()
