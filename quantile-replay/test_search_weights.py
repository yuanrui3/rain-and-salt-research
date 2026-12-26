"""All code boundaries, equality convention and multi-time sharing."""
from fractions import Fraction as Q
from search_weights import recover


def verify(bits,l,r,offsets):
    scale = 2**bits-1
    cuts = [l+(r-l)*x for x in offsets]
    calls = []
    def replay(x,indices):
        calls.append(x)
        if indices is None:
            indices = range(len(cuts)+1)
        return [i==len(cuts) or x<=cuts[i] for i in indices]
    codes,loads = recover(l,r,bits,replay)
    assert calls[:2]==[l,r] and calls[2:]==list(loads)
    grid = [l+(r-l)*Q(2*j+1,2*scale) for j in range(scale)]
    counts = {i:sum(x<=c for x in grid) for i,c in enumerate(cuts)}
    assert codes==counts
    # Independently count distinct binary prefixes by depth.
    indices = {x:j+1 for j,x in enumerate(grid)}
    for depth in range(bits):
        suffix = bits-depth
        expected = {c>>suffix for c in counts.values()}
        taken = [x for x in loads if indices[x]%(1<<suffix)==1<<(suffix-1)]
        assert len(taken)==len(expected)
    assert sum(loads.values())==bits*len(cuts)
    assert len(loads)==sum(len({c>>k for c in counts.values()}) for k in range(1,bits+1))
    return len(cuts)


n = 0
for b in (1,4,8):
    s = 2**b-1
    for l,r in [(Q(0),Q(1)),(Q(11,23),Q(12,23))]:
        offsets = [Q(2*j+1,2*s)+d for j in range(s) for d in (-Q(1,10**25),Q(0),Q(1,10**25))]
        for subset in [[],offsets,offsets[::-1],offsets[:2]*13,offsets[::7]]:
            n += verify(b,l,r,subset)
        for x in offsets:
            n += verify(b,l,r,[x])
try:
    recover(Q(0),Q(1),4,lambda x,idx:[x])
except ArithmeticError:
    pass
else:
    raise AssertionError('Third symbol went undetected')
print('PASS',n,'coordinate weights, ties and independent prefix counts')

def example(x,indices):
    return [x<=Q(7,10)]

codes,loads = recover(Q(0),Q(1),4,example)
assert codes=={0:11} and [int(x*15) for x in loads]==[7,11,9,10]
assert recover(Q(0),Q(1),4,lambda x,i:[x<Q(7,10)])[0]=={0:10}

# Endpoints match and the anomalous state lies between all probes.
def hidden(x,indices):
    return [Q(1,10000)<x<Q(1,1000)]

assert hidden(Q(1,2000),None)==[True]
for b in (1,4,8):
    assert recover(Q(0),Q(1),b,hidden)==({},{})
    assert all(not hidden(Q(2*j+1,2*(2**b-1)),None)[0] for j in range(2**b-1))
print('PASS half-tie example and double change invisible to the entire grid')
