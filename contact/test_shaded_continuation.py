"""Explicit histories and continuations, with no fitted tables."""
from itertools import product


def reachable(n):
    rows = [tuple(range(n+1))]
    seen = set(rows)
    for row in rows:
        for d in (-1,1):
            g = tuple(min(n,max(x+d,0)) for x in row)
            if g not in seen:
                seen.add(g)
                rows.append(g)
    return rows


def signature(values,history,continuations):
    return tuple(values[g[b]]-values[g[a]]
                 for g in continuations for a,b in zip(history,history[1:]))


cases = 0
for n in range(6):
    maps = reachable(n)
    for values in product((0,1),repeat=n+1):
        actual = {signature(values,f,maps) for f in maps}
        r = next((k for k in range(n) if values[k]!=values[k+1]),None)
        if r is None:
            assert len(actual)==1
        else:
            queries = [tuple(r+int(x>j) for x in range(n+1)) for j in range(n)]
            assert set(queries)<=set(maps)
            probes = {signature(values,f,queries) for f in maps}
            assert len(probes)==len(actual)==1+sum(k*k for k in range(1,n+1))
        cases += 1
print(cases,'binary tables checked under every reachable continuation.')
