"""Independent matrix criterion and exact reconstructed scores."""
from fractions import Fraction as Q
from itertools import product
from random import Random
from math import hypot,sqrt
from pooled_identification import criterion,witness


def matrices(rows):
    keys = list(dict.fromkeys(k for w,r in rows for k in r))
    terms = []
    for x,y in product(keys,repeat=2):
        i,a = Q(0),Q(0)
        for w,r in rows:
            def delta(key):
                return [int(r[j+1]==key)-int(r[j]==key) for j in (0,2)]
            j,k = delta(x)
            l,m = delta(y)
            i += w*(j-k)*(l-m)
            a += w*Q(j*l+k*m,2)
        terms.append((i,a))
    if any(i==0 and a for i,a in terms):
        return None
    ratios = {a/i for i,a in terms if i}
    return None if len(ratios)>1 else next(iter(ratios),Q(0))


def scores(rows,f):
    E,I,A,W = [Q(0)]*4
    for w,r in rows:
        a,b,c,d = [f[k] for k in r]
        E += w*(a*a+b*b+c*c+d*d)/4
        I += w*(b-a+c-d)**2
        A += w*((b-a)**2+(d-c)**2)/2
        W += w
    return E/W,I/W,A/W


def audit(rows):
    answer,pair = criterion(rows)
    assert answer==matrices(rows)==criterion(list(reversed(rows)))[0]
    if answer is not None:
        assert pair is None
        return 0
    x,y = witness(rows)
    first,second = scores(rows,x),scores(rows,y)
    assert first[:2]==second[:2] and first[2]!=second[2]
    # Both decoders can even share the same scalar reference of 1/2.
    for f in (x,y):
        assert all(0<(1+v)/2<1 for v in f.values())
        for v in f.values():
            assert abs(hypot(v/2,0,sqrt(1-v*v/4))-1)<1e-14
    return 1


tested = ambiguous = 0
for r in product(range(4),repeat=4):
    ambiguous += audit([(1,r)])
    tested += 1
# Restricted growth strings enumerate equality patterns once up to relabeling.
def patterns(prefix=(0,)):
    if len(prefix)==8:
        yield prefix
    else:
        for label in range(max(prefix)+2):
            yield from patterns(prefix+(label,))


paired = [0,0]
flips = [0,0]
for count,r in enumerate(patterns(),1):
    flags = []
    for j,w in enumerate((1,Q(2,3))):
        result = audit([(1,r[:4]),(w,r[4:])])
        flags.append(result)
        paired[j] += result
        ambiguous += result
        tested += 1
    if flags[0]!=flags[1]:
        flips[flags[0]] += 1
        assert matrices([(1,r[:4]),(1,r[4:])])==Q(1,2)
assert count==4140 and paired==[3422,3442] and flips==[20,0]
print('Two-row patterns',count,'ambiguous with equal and unequal weights',*paired)
rng = Random(319)
for _ in range(300):
    rows = [(Q(rng.randint(1,8),rng.randint(1,7)),tuple(rng.randrange(6) for _ in range(4)))
            for j in range(rng.randrange(1,10))]
    ambiguous += audit(rows)
    tested += 1
assert 0<ambiguous<tested
example = [(1,'AAAB'),(1,'ACCA')]
for weights,A in [([1,17,1],Q(1,16)),([3,3,11],Q(1,32))]:
    f = dict(zip('ABC',[Q(k,32) for k in weights]))
    assert scores(example,f)==(Q(37,1024),Q(1,8),A)
assert criterion(example)[0] is None
assert criterion([(1,'AAAB')])[0]==Q(1,2)
assert criterion([(1,'ACCA')])[0]==Q(1,4)
assert criterion([(1,'ABAB'),(1,'ABBA')])[0]==Q(1,2)
assert criterion([(1,'ABAB'),(1,'CDDC')])[0] is None
for bad in [[],[(0,'AAAA')],[(1,'ABC')],[(.5,'ABBA')]]:
    try:
        criterion(bad)
    except ValueError:
        continue
    raise AssertionError('Invalid observations accepted')
print('PASS',tested,'scalar matrix comparisons,',ambiguous,'exact witness pairs, shared and disjoint labels')
