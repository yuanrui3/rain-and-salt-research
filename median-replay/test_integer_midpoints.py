"""Check both bracketing choices by independent enumeration of integer starts."""
from fractions import Fraction as Q
from itertools import combinations,product


def test(length,indices,costs,include_left):
    # The input law is continuous uniform on [0,length]. Switch positions
    # are inside unit grid gaps. Integrate by exact quarter-cell masses.
    cuts = [Q(i,4) for i in indices]
    def state(x):
        return [x<=c for c in cuts]
    population = [state(Q(2*i+1,8)) for i in range(4*length)]
    def score(x):
        target = state(x)
        return Q(sum(c for y in population for a,b,c in zip(target,y,costs,strict=True)
                     if a!=b),len(population))
    first = 0 if include_left else 1
    exact = Q(length,2)
    base = score(exact)
    series = [score(k) for k in range(first,length+1)]
    candidates = {length//2,(length+1)//2}
    candidates = [k for k in candidates if k>=first]
    assert min(series)==min(score(k) for k in candidates)
    for k in candidates:
        crossed = [j for j,c in enumerate(cuts) if (k<=c)!=(exact<=c)]
        delta = score(k)-base
        assert delta==sum(abs(2*cuts[j]/length-1)*costs[j] for j in crossed)
        assert 0<=delta<=Q(sum(costs[j] for j in crossed),length)
    return base,series


count = 0
for length in range(1,9):
    for pair in combinations(range(1,4*length,2),2):
        for costs,closed in product(((9,1),(1,9),(0,5)),(False,True)):
            test(length,pair,costs,closed)
            count += 1
assert test(1,(1,3),(9,1),True)==(Q(5,2),[7,3])
assert test(1,(1,3),(1,9),True)==(Q(5,2),[3,7])
assert (2*(2**32-1)-1).bit_length()==33
print('PASS',count,'bracketing optima, regret identities and weighted reversal')

from random import Random
rng = Random(2401)
checks = 0
for n in range(1,9):
    for _ in range(12):
        masses = [rng.randint(1,20) for _ in range(n)]
        costs = [(rng.randint(1,12),rng.randint(1,12)) for _ in range(n)]
        losses = [test(1,(1,3),pair,True)[1] for pair in costs]
        values = [mass*(l-r) for mass,(l,r) in zip(masses,losses,strict=True)]
        prior = sum(mass*l for mass,(l,r) in zip(masses,losses,strict=True))
        best = sorted((x for x in values if x>0),reverse=True)
        for cap in range(n+1):
            optimum = min(sum(mass*loss[bit] for mass,loss,bit in zip(masses,losses,bits,strict=True))
                          for bits in product((0,1),repeat=n) if sum(bits)<=cap)
            assert prior-optimum==sum(best[:cap])
            checks += 1
print('PASS',checks,'small archives against all affordable flag assignments')

def packed(indices):
    assert len(indices)<=2218 and indices==sorted(set(indices))
    assert all(0<=x<2218 for x in indices)
    bitmap = sum(1<<i for i in indices).to_bytes(278,'little')
    payload = sum(i<<(j*12) for j,i in enumerate(indices))
    listing = len(indices).to_bytes(2,'little')+payload.to_bytes((12*len(indices)+7)//8,'little')
    return bitmap,listing


def read(bitmap,listing):
    n = int.from_bytes(listing[:2],'little')
    assert n<=2218 and len(listing)==2+(n*12+7)//8
    assert len(bitmap)==278 and bitmap[-1]<4
    decoded = [i for i in range(2218) if bitmap[i//8]&(1<<(i%8))]
    result = []
    buffer = bits = 0
    for byte in listing[2:]:
        buffer |= byte<<bits
        bits += 8
        if bits>=12:
            result.append(buffer%4096)
            buffer >>= 12
            bits -= 12
    assert len(result)==n and result==decoded and not buffer
    return result

for n in [0,1,2,183,184,185,2217,2218]:
    indices = sorted(rng.sample(range(2218),n))
    bitmap,listing = packed(indices)
    assert read(bitmap,listing)==indices
    assert (len(listing)<len(bitmap))==(n<184)
    assert (len(listing)==len(bitmap))==(n==184)
    if n==185:
        assert len(listing)==280
bitmap,listing = packed([2217])
for pair in [(bitmap[:-1]+bytes([6]),listing),(bitmap,listing[:-1]+bytes([248])),
             (bitmap,listing[:-1]),(bitmap,bytes(2)+listing[2:])]:
    try:
        read(*pair)
    except AssertionError:
        continue
    raise AssertionError('Malformed override accepted')
print('PASS 12-bit identifier and bitmap round trips, crossover and four corruptions')
