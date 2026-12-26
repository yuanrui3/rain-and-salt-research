"""Enumerate maps and their complete observable responses on short chains."""
from itertools import product
from action_count import count
from action_probe import first_full
from action_raw import raw_count


def advance(rows,n):
    return rows | {tuple(min(n,max(0,x+d)) for x in f)
                   for f in rows for d in (-1,1)}


def direct(table,maps,words):
    n = len(table)-1
    signatures = set()
    for f in maps:
        record = []
        for w in words:
            states = [w[i] for i in f]
            origin = table[states[0]]
            # Subtract the no-action answer at a different first input
            # to recover any requested ordered pair.
            record.extend(table[min(n,i+d)]-origin for i in states for d in (0,1))
        signatures.add(tuple(record))
    return len(signatures)


cases = 0
for n in range(1,6):
    start = {tuple(range(n+1))}
    maps = start
    while maps!=advance(maps,n):
        maps = advance(maps,n)
    for table in product(range(3 if n<=3 else 2),repeat=n+1):
        words = start
        previous = 0
        for h in range(n+1):
            expected = direct(table,maps,words)
            assert previous<=expected==count(table,h,check=True)
            if h<=1:
                assert expected==raw_count(table,h)
            full = first_full(table)
            assert (expected==len(maps))==(full is not None and h>=full)
            previous = expected
            words = advance(words,n)
            cases += 1
print('Explicit query counts verified on',cases,'table and horizon combinations.')
