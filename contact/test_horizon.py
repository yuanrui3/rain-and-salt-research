"""Brute-force future observations from every starting state."""
from itertools import product
from horizon import counts


def step(row,d):
    return tuple(min(len(row)-1,max(0,v+d)) for v in row)


def histories(n):
    rows = [tuple(range(n+1))]
    seen = set(rows)
    for row in rows:
        for d in (-1,1):
            nxt = step(row,d)
            if nxt not in seen:
                rows.append(nxt)
                seen.add(nxt)
    return rows


def signatures(table,rows):
    future = [rows[0]]
    seen = set(future)
    n = len(table)-1
    for h in range(n+1):
        answers = {tuple(table[g[x]]-table[g[f[0]]] for g in future for x in f)
                   for f in rows}
        yield len(answers)
        for g in future.copy():
            for d in (-1,1):
                nxt = step(g,d)
                if nxt not in seen:
                    seen.add(nxt)
                    future.append(nxt)


tested = 0
for n in range(6):
    rows = histories(n)
    for table in product(range(3),repeat=n+1):
        result = counts(table,range(n+1))
        assert list(result.values()) == list(signatures(table,rows))
        tested += 1
print(tested,'invented tables matched all query horizons through the cap')

# Two edges agree after every monotone move up to two steps but differ
# after a reversal because the first edge has already collapsed.
f = (0,1,1,1,2,2,2)
identity = tuple(range(7))
def edge(row,j):
    return f[row[j+1]]-f[row[j]]
for d in (-1,1):
    row = identity
    for _ in range(3):
        assert edge(row,0) == edge(row,3)
        row = step(row,d)
row = step(step(identity,-1),1)
assert edge(row,0)==0 and edge(row,3)==1
