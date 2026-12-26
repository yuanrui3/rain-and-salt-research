"""Check all equality partitions by direct endpoint scores and scalar witnesses."""
from fractions import Fraction as Q
from itertools import product,combinations
from math import dist,sqrt,hypot
from shared_errors import generators,section,witness


# Independent closed forms from centering the free scalar endpoint values.
def expected(key,E,I):
    if key in ('0000','0011'):
        return (0,0) if not I else None
    if key=='0101':
        return (0,4*E) if not I else None
    if key=='0110':
        return (I/4,I/4) if I<=16*E else None
    if key in ('0001','0010','0100','0111'):
        return (I/2,I/2) if 3*I<=16*E else None
    if key in ('0012','0122'):
        return (I/2,I/2) if I<=8*E else None
    if key in ('0102','0121'):
        return (I/4,4*E-I/4) if I<=8*E else None
    if key in ('0112','0120'):
        return (I/4,2*E+I/8) if I<=16*E else None
    assert key=='0123'
    return (I/4,4*E) if I<=16*E else None


def score(raw):
    a,b,c,d = raw
    return (sum(x*x for x in raw)/4,((b-a)-(d-c))**2,((b-a)**2+(d-c)**2)/2)


def physical(key,errors):
    for i,j in combinations(range(4),2):
        if key[i]==key[j]:
            assert errors[i]==errors[j]
    # Realize signed errors by pairs of scalar lookups and unit-vector lookups.
    pred = [(1+x)/2 for x in errors]
    truth = [(1-x)/2 for x in errors]
    assert all(0<=x<=1 for x in pred+truth)
    normal = [(x/2,0,sqrt(1-x*x/4)) for x in errors]
    reference = [(-x,y,z) for x,y,z in normal]
    assert all(abs(hypot(*v)-1)<1e-14 for v in normal+reference)
    for recovered in ([x-y for x,y in zip(pred,truth)],
                      [x[0]-y[0] for x,y in zip(normal,reference)]):
        assert dist(score(recovered),score(errors))<1e-13


keys = [''.join(s) for s in product('0123',repeat=4)
        if all(int(x)<=max(map(int,s[:i]),default=-1)+1 for i,x in enumerate(s))]
assert len(keys)==15
valid = blocked = direct = 0
for key in keys:
    modes = list(generators(key))
    assert len(modes)==len(set(key))
    for v,x,y in modes:
        E,I,A = score(list(map(Q,v)))
        assert E>0 and (I/E,A/E)==(x,y)
        assert all(v[i]==v[j] for i,j in combinations(range(4),2) if key[i]==key[j])
    for (u,_,_),(v,_,_) in combinations(modes,2):
        assert sum(a*b for a,b in zip(u,v))==0
    for values in product(range(-3,4),repeat=len(set(key))):
        E,I,A = score([Q(values[int(i)]) for i in key])
        lo,hi = section(key,E,I)
        assert lo[0]<=A<=hi[0]
        direct += 1
    for E in (Q(0),Q(1,1000),Q(1,4)):
        for j in range(52):
            I = Q(j,3)*E if E else Q(j)
            truth = expected(key,E,I)
            try:
                lo,hi = section(key,E,I)
            except ValueError:
                assert truth is None
                blocked += 1
                continue
            assert truth==(lo[0],hi[0])
            valid += 1
            for t in (0,Q(2,5),1):
                sample = witness(lo,hi,t)
                assert dist(score(sample),(E,I,(1-t)*lo[0]+t*hi[0]))<1e-13
                physical(key,sample)

for args in [('000',Q(1),0),('0000',True,0),('0123',-1,1),('0123',Q(1),1.)]:
    try:
        section(*args)
    except ValueError:
        continue
    raise AssertionError('Invalid input accepted')
print('PASS 15 partitions,',direct,'integer assignments,',valid,'feasible sections,',
      blocked,'infeasible sections and',3*valid,'scalar and unit-normal witnesses')
