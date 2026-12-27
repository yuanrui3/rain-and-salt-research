"""Distinguish endpoint relations with compatible left and right contexts."""
from itertools import product,combinations
from gap_relative import kinds,values,initial,advance
from gap_chunk import join,extrema,project


def closure(types):
    known = {(a,b):{frozenset()} for a,b in product(types,repeat=2)}
    for a in types:
        front = initial([a],False)
        while front:
            for b,r in front:
                known[a,b].add(r)
            front = {(b,r) for b,r in advance(front,types,False) if r not in known[a,b]}
    return known


def main():
    types = sorted(kinds(2))
    bank = closure(types)
    left = {t:{frozenset(y for x,y in r) for s in types for r in bank[s,t]} for t in types}
    right = {t:{frozenset(x for x,y in r) for s in types for r in bank[t,s]} for t in types}
    for t in types:
        assert left[t]==right[t]
        print('type',*t,'subsets',len(left[t]),'forced',*(v for v in values(t) if {v} in left[t]))
    sig = {}
    print('first last relations signatures')
    for (a,b),relations in bank.items():
        cases = list(product(left[a],right[b]))
        table = {r:tuple(any(x in l and y in h for x,y in r) for l,h in cases) for r in relations}
        for r,s in combinations(table,2):
            if table[r]!=table[s]:
                assert any(bool(r.intersection(product(l,h)))!=bool(s.intersection(product(l,h)))
                           for l,h in cases)
        sig[a,b] = table
        print(types.index(a),types.index(b),len(table),len(set(table.values())))
    total = 0
    for a,b,c in product(types,repeat=3):
        seen = {}
        for x,y in product(bank[a,b],bank[b,c]):
            pairs = frozenset((i,k) for i,j in x for u,k in y if j==u)
            assert pairs==project(join(extrema(x),extrema(y)))
            key = sig[a,b][x],sig[b,c][y]
            out = sig[a,c][pairs]
            assert seen.setdefault(key,out)==out
            total += 1
    print('joins',total)
    for name,m in [('relations',max(map(len,bank.values()))),
                   ('signatures',max(len(set(s.values())) for s in sig.values()))]:
        n = (m-1).bit_length()
        print(name,m,n,n+6)


if __name__=='__main__':
    main()
