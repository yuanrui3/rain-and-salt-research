"""Explicit words and query answers, independent of the refinement rule."""
from itertools import product
from action_probe import depths, first_full


def expand(maps,n):
    return maps | {tuple(max(0,min(n,x+d)) for x in f)
                   for f in maps for d in (-1,1)}


cases = 0
for n in range(1,6):
    identity = tuple(range(n+1))
    maps = {identity}
    while True:
        extended = expand(maps,n)
        if extended==maps:
            break
        maps = extended
    assert len(maps)==n+1+n*(n+1)*(2*n+1)//6
    for table in product(range(3 if n<=3 else 2),repeat=n+1):
        words = {identity}
        expected = None
        for h,labels in enumerate(depths(table)):
            signatures = [tuple(table[min(n,w[i]+1)]-table[w[i]] for w in words)
                          for i in identity]
            assert all((labels[i]==labels[j])==(signatures[i]==signatures[j])
                       for i in identity for j in identity)
            # Subtract the no-action row at any first input from either row.
            responses = set()
            for f in maps:
                record = tuple(table[min(n,w[f[i]]+action)]-table[w[f[0]]]
                               for w in words for action in (0,1) for i in identity)
                responses.add(record)
            assert (len(responses)==len(maps))==(len(set(labels))==n+1)
            if len(responses)==len(maps):
                expected = h
            words = expand(words,n)
        assert first_full(table)==expected
        assert (expected is None)==(len(set(table))==1)
        cases += 1
for n in (1,2,5,255):
    assert first_full([0]+[1]*n)==n-1
    assert first_full(list(range(n+1)))==n-1
print('All map answers and state partitions checked on',cases,'tables.')
