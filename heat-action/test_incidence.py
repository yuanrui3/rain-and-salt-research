"""Exact contrasts. Recover quadratic coefficients by probing scalar lookups."""
from itertools import combinations,combinations_with_replacement,product
from random import Random
from incidence import rejector,normals,loss,Q,sparse


def oracle(pairs,counts,selected,n):
    # Compute the quadratic difference using observed losses, not row vectors.
    # Rank ≤2 since it is the product of two linear forms. Hence all principal
    # minors of order ≥3 vanish. Check every remaining principal minor.
    def risks(active):
        values = [int(b in active)-int(a in active) for a,b in pairs]
        return [sum(c*(pred-y)**2 for c,y in zip(counts,values)) for pred in values]
    diagonal = [risks({i}) for i in range(n)]
    both = {(i,j):risks({i,j}) for i,j in combinations(range(n),2)}
    for k in range(len(pairs)):
        d = [a[k]-a[selected] for a in diagonal]
        if min(d)<0:
            return False
        for (i,j),values in both.items():
            cross = values[k]-values[selected]-d[i]-d[j]
            if cross**2>4*d[i]*d[j]:
                return False
    return True


def verify(pairs,counts,selected,n,lift):
    probs = tuple(Q(c,sum(counts)) for c in counts)
    out = rejector(pairs,probs,selected,n)
    assert sparse(pairs,probs,selected)==(out is None)==oracle(pairs,counts,selected,n)
    if out is None:
        return 0
    index,f = out
    assert min(f)==0 and max(f)==1
    table = [(x,) for x in f]
    assert loss(pairs,probs,table,index)<loss(pairs,probs,table,selected)
    if lift:
        unit = normals(pairs,probs,f,selected,index)
        assert all(sum(x*x for x in row)==1 and row[2]>=0 for row in unit)
        assert loss(pairs,probs,unit,index)<loss(pairs,probs,unit,selected)
    return 1


total = rejected = 0
for pairs in combinations_with_replacement(product(range(3),repeat=2),3):
    for counts in [(1,1,1),(1,2,1),(0,1,2),(9,2,9)]:
        for selected in range(3):
            rejected += verify(pairs,counts,selected,3,True)
            total += 1
rng = Random(123)
for _ in range(200):
    n,k = rng.randint(2,7),rng.randint(2,8)
    pairs = [(rng.randrange(n),rng.randrange(n)) for t in range(k)]
    rejected += verify(pairs,[rng.randrange(1,20) for t in pairs],rng.randrange(k),n,True)
    total += 1
assert 0<rejected<total
cases = [(0,0),(0,1),(1,1)]
assert verify(cases,[9,2,9],1,2,True)==1
assert verify(cases,[1,3,1],1,2,True)==0
assert verify([(0,1),(1,2),(2,0),(0,0)],[1]*4,3,3,True)==0
for bad in [([(-1,0)],[Q(1)],0,2), (cases,[Q(1)]*3,1,2),
            (cases,[Q(1),Q(-1),Q(1)],1,2), (cases,[.5,.5,0.],1,2)]:
    try:
        rejector(*bad)
    except ValueError:
        continue
    raise AssertionError('Invalid input accepted')
print('PASS',total,'exact scalar quadratic audits and',rejected,'strict rational normal witnesses')

# An observed symbol may have a large identifier. Avoid a dense alphabet.
huge = 10**15
assert sparse([(huge,2),(2,3),(3,huge),(0,0)],[Q(1,3)]*3+[Q(0)],3)
assert sparse([(1,0),(0,1),(2,2)],[Q(3,4),Q(1,4),Q(0)],2)
assert sparse([(1,0),(0,1),(2,2)],[Q(3,4),Q(1,4),Q(0)],0)
assert not sparse([(1,0),(0,1),(2,2)],[Q(4,5),Q(1,5),Q(0)],2)
assert not sparse([(0,1),(1,2),(0,2)],[Q(99,100),Q(1,100),Q(0)],0)
assert sparse([(0,1),(1,2),(0,2)],[Q(1),Q(0),Q(0)],0)
print('PASS sparse balance, signed line ties, noncollinear zero-mass rival and point mass')

# A strict majority and all two-valued lookups can miss a reversal.
p = [(0,0),(0,1),(0,2)]
w = [Q(3,5),Q(1,5),Q(1,5)]
for t in product([(0,),(1,)],repeat=3):
    risks = [loss(p,w,t,i) for i in range(3)]
    assert risks[0]==min(risks)
t = [(Q(0),),(Q(1,4),),(Q(1),)]
assert [loss(p,w,t,i) for i in range(3)]==[Q(17,80),Q(3,20),Q(57,80)]
unit = [(0,0,1),(Q(8,17),0,Q(15,17)),(1,0,0)]
assert all(sum(x*x for x in row)==1 for row in unit)
assert [loss(p,w,unit,i) for i in range(3)]==[Q(38,85),Q(6,17),Q(24,17)]
assert not sparse(p,w,0)
assert verify(p,[3,1,1],0,3,True)
print('PASS 60 percent majority, all binary probes and two strict multivalued reversals')
