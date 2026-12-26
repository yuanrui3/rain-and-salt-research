"""Check marginal transport by exhaustive matching on small invented laws."""
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations_with_replacement,permutations


def compare(cuts,s):
    def code(p):
        return int(s*p+Q(1,2))
    def at(x):
        return tuple(x<=p for p in cuts)
    edges = [Q(0),*sorted(set(cuts)),Q(1)]
    true = {at((a+b)/2):b-a for a,b in zip(edges,edges[1:])}
    assert len(true)==len(edges)-1 and sum(true.values())==1
    probes = [at(Q(2*j+1,2*s)) for j in range(s)]
    counts = Counter(probes)
    assert set(counts)<=set(true)
    tv = sum(abs(weight-Q(counts[x],s)) for x,weight in true.items())/2
    gap = sum(abs(b-a-Q(code(b)-code(a),s)) for a,b in zip(edges,edges[1:]))/2
    assert tv==gap
    return at,probes,tv


def hamming(x,y):
    return sum(a!=b for a,b in zip(x,y,strict=True))


count = 0
for cuts in combinations_with_replacement([Q(i,6) for i in range(1,6)],3):
    for s in (1,3):
        at,probes,tv = compare(cuts,s)
        q = [Q(int(s*p+Q(1,2)),s) for p in cuts]
        bound = sum(abs(a-b) for a,b in zip(cuts,q,strict=True))
        true = [at(Q(2*i+1,12)) for i in range(6)]
        shared = [probes[i*s//6] for i in range(6)]
        def cost(replayed):
            return Q(sum(hamming(x,y) for x,y in zip(true,replayed,strict=True)),6)
        assert cost(shared)==bound==min(cost(order) for order in set(permutations(shared)))
        independent = Q(sum(hamming(x,y) for x in true for y in shared),36)
        excess = sum(2*min(p,r)*(1-max(p,r)) for p,r in zip(cuts,q,strict=True))
        assert independent==bound+excess
        count += 1
at,probes,_ = compare([Q(1,2)],255)
assert probes.count((True,))==128
assert Q(128,255)-Q(1,2)==Q(1,510)
assert Q(sum(hamming(at(x),y) for x in (0,1) for y in probes),510)==Q(1,2)
for s in (1,15,255):
    cuts = [Q(2*j+1,2*s)+Q(d,1000*s) for j in range(s) for d in (-1,1)]
    assert compare(cuts,s)[2]==Q(998,1000)
    if s==255:
        assert max(abs(p-Q(int(p*s+Q(1,2)),s)) for p in cuts)<Q(2,1000)
print('PASS',count,'exact matching optima and three histories with total variation 0.998')
