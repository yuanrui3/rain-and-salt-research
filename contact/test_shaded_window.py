"""Count direct output-contrast signatures of reachable maps on tiny tables."""
from itertools import product
from shaded_window import word_count,prefix_count

count = 0
for n in range(7):
    states = [tuple(range(n+1))]
    seen = set(states)
    for row in states:
        for d in (-1,1):
            new = tuple(min(n,max(0,x+d)) for x in row)
            if new not in seen:
                seen.add(new)
                states.append(new)
    for v in product(range(3),repeat=n+1):
        outputs = {tuple(v[x]-v[row[0]] for x in row) for row in states}
        assert word_count(v) == prefix_count(v) == len(outputs)
        count += 1
for v,expected in [([42]*256,1),(list(range(256)),32641),
                   ([x*x for x in range(256)],5559681)]:
    assert word_count(v) == prefix_count(v) == expected
print(count,'tiny tables matched direct enumeration plus three byte controls')
