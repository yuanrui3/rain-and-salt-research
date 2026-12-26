"""Endpoint arithmetic at grid sizes too large to enumerate cell by cell."""
from fractions import Fraction as Q
from construct import codes,greedy
from certificate import runs,verify
from overlap import interior_cover

for p in (16,24,32,48):
    m = 2**p-1
    q = m//2
    x = Q(q,m)
    eps = Q(1,10**42)
    cuts = [(x-3*eps,x-eps),(x,x),(x+eps,x+3*eps)]
    assert len({float(a) for a,b in cuts})==1
    assert codes(cuts,m)==[(q-1,True),(q,False),(q,True)]
    cells = runs(cuts,m)
    assert cells==[(0,0,0),(q,0,1),(q+1,2,3),(q+2,3,3)]
    path = [(0,),(1,),(2,)]
    last = lambda i:min(3,i+1)
    result,missing = greedy(path,codes(cuts,m),m,last)
    assert result==[(q,q),(m,m)] and missing is None
    verify(result,missing,cells,m,[0,0,1,2],[1,2,3,3])
    for mutation in [[(q-1,q),(m,m)],[(q+1,q),(m,m)],[(q,q),(m-1,m)]]:
        try:
            verify(mutation,None,cells,m,[0,0,1,2],[1,2,3,3])
        except AssertionError:
            continue
        raise AssertionError('Corrupt table accepted')
    # Move the aligned cut to the left. One unsplittable cell with two
    # changes has no attainable middle path, even with very many records.
    displaced = [cuts[0],(x-eps/2,x-eps/2),cuts[2]]
    cells = runs(displaced,m)
    records,missing = greedy(path,codes(displaced,m),m,last)
    assert missing==q
    verify(records,missing,cells,m,[0,0,1,2],[1,2,3,3])
assert interior_cover(3,lambda i:i) is None
assert interior_cover(0,lambda i:i)==[(0,0,0)]
print('PASS 16 through 48 bits, sub-float displacements and 12 invalid tables')
