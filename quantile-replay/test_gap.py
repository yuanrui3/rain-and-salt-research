"""Enumerate words and solve the query hitting problem by exhaustive subsets."""
from itertools import product
from gap import observe_count,transitions,audit,gaps,witness


def run(bits):
    n=2**bits-1
    buckets=[[] for _ in range(n+1)]
    for s in product((0,1),repeat=n):
        if transitions(s)>3:continue
        c,seen=observe_count(bits,s)
        mismatches=sum(1<<i for i,y in enumerate(s) if y!=int(i<c))
        buckets[c].append((abs(sum(s)-c),mismatches,seen))
    for c,rows in enumerate(buckets):
        points=rows[0][2]
        assert all(p==points for _,_,p in rows)
        runs=gaps(n,points)
        assert max(d for d,_,_ in rows)==max(map(len,runs),default=0)
        for r in runs:
            w=witness(n,c,r)
            assert observe_count(bits,w)==(c,points) and abs(sum(w)-c)==len(r)
        candidates=sorted(set(range(n))-points)
        best=[n+1]*(n+1)
        for flags in product((0,1),repeat=len(candidates)):
            probe=sum(1<<j for j,v in zip(candidates,flags) if v)
            worst=max(d for d,m,_ in rows if not probe&m)
            best[worst]=min(best[worst],sum(flags))
        for e in range(n+1):
            assert min(best[:e+1])==len(audit(runs,e))
    print('PASS',bits,sum(map(len,buckets)),'admissible words')


if __name__=='__main__':
    assert __debug__
    run(1)
    run(4)
    w=tuple(int(4<=i<=6 or i>=8) for i in range(15))
    assert transitions(w)==5 and observe_count(4,w)==(0,{0,1,3,7})
    assert sum(w)==10>7
