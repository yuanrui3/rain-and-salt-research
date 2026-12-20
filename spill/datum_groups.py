"""Combine tied-height reachability classes under a common sign assignment."""
from itertools import product


def subsets(bits):
    mask = bits
    while True:
        yield mask
        if not mask:
            break
        mask = (mask-1)&bits


def grouped(bits,access,level,shared):
    """access(level, mask) returns hashable open and closed wet-site masks."""
    outcomes = {}
    for mask in subsets(bits):
        pair = access(level,mask|shared)
        count,first = outcomes.get(pair,(0,mask))
        outcomes[pair] = count+1,min(first,mask)
    assert sum(n for n,_ in outcomes.values())==1<<bits.bit_count()
    return [(pair,n,first) for pair,(n,first) in outcomes.items()]


def classes(blocks,passage,access):
    """One disjoint block per nontrivial level, and a single shared bit."""
    assert passage>0 and passage.bit_count()==1
    all_bits = passage
    for group in blocks:
        assert group>=0 and group&all_bits==0
        all_bits |= group
    total = 0
    for shared in (0,passage):
        factors = [grouped(bits,access,z,shared) for z,bits in enumerate(blocks,1)]
        for choice in product(*factors):
            n,first = 1,shared
            pairs = []
            prev = (0,0)
            for (opened,closed),count,mask in choice:
                assert closed&~opened==0
                assert prev[0]&~opened==prev[1]&~closed==0
                prev = opened,closed
                pairs.append(prev)
                n *= count
                first |= mask
            total += n
            yield tuple(pairs),n,first
    assert total==1<<all_bits.bit_count()


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    # Artificial six-sign example with redundant bits. The same bit affects
    # the lower open threshold and the upper closed threshold.
    blocks = (5,10,16)
    shared = 32
    def example(z,m):
        if z==1:
            return (0 if m&37 else 1),0
        if z==2:
            return (1 if m&10 else 3),1
        return 7,(1 if m&48 else 3)
    for top in (0,shared):
        expected = {}
        for m in range(top,top+32):
            key = tuple(example(z,m) for z in range(1,4))
            expected.setdefault(key,[]).append(m)
        actual = {pairs:(n,mask) for pairs,n,mask in classes(blocks,shared,example)
                  if mask&shared==top}
        assert actual=={k:(len(v),min(v)) for k,v in expected.items()}
    for bad in ((1,3),(0,32)):
        try:
            list(classes(bad,shared,example))
        except AssertionError:
            continue
        raise AssertionError('accepted overlapping assignment')
    print('All 64 synthetic maps matched in class, count and first mask')
    from random import Random
    rng = Random(237)
    for trial in range(300):
        count = rng.randint(2,11)
        bits = [1<<i for i in range(count)]
        rng.shuffle(bits)
        shared = bits.pop()
        blocks = [0]*3
        for i in bits:
            blocks[rng.randrange(3)] |= i
        def prefix(z,m):
            w = 2*z-int(bool(m&blocks[z-1]))-int(bool(m&shared))
            return (1<<(w+1))-1,(1<<w)-1
        ref = {}
        for m in range(1<<count):
            key = (bool(m&shared),tuple(prefix(z,m) for z in range(1,4)))
            ref.setdefault(key,[]).append(m)
        actual = {(bool(m&shared),p):(n,m) for p,n,m in classes(blocks,shared,prefix)}
        assert actual=={k:(len(v),min(v)) for k,v in ref.items()}
    print('300 random block layouts verified against exhaustive enumeration')
