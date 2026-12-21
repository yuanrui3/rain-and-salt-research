"""Check the feasibility of a binary source-disjoint split without reading outcomes."""
from dataclasses import dataclass
from itertools import product

FACTORS = ('storm', 'surface', 'path')
KEYS = frozenset((*FACTORS, 'example', 'variant', 'parents', 'fixed'))
DEMO = tuple('-'.join(c) for c in product(('A','B'), ('early','late'), ('one','two')))


@dataclass(frozen=True)
class Result:
    components: tuple
    forced_train: int
    forced_test: int
    possible_test_counts: tuple


def valid(key):
    return type(key) is str and bool(key) and key.strip() == key


def names(seq, empty=False):
    if (type(seq) not in (list,tuple) or (not empty and not seq)
            or not all(map(valid,seq)) or len(set(seq)) != len(seq)):
        raise ValueError('expected distinct identifiers')
    return frozenset(seq)


def examples(records, required):
    required = names(required)
    seen, groups = {}, {}
    for rec in records:
        if type(rec) is not dict or rec.keys() != KEYS:
            raise ValueError('unexpected schema')
        if not all(valid(rec[k]) for k in (*FACTORS, 'example', 'variant')):
            raise ValueError('missing identity')
        unit, key, fixed = rec['example'], rec['variant'], rec['fixed']
        if fixed is not None and (not valid(fixed) or fixed not in ('train','test')):
            raise ValueError('invalid assignment')
        if key not in required or key in seen.setdefault(unit,set()):
            raise ValueError('unknown or duplicate variant')
        seen[unit].add(key)
        ids = frozenset((k,rec[k]) for k in FACTORS)
        ids |= frozenset(('parent',p) for p in names(rec['parents'],empty=True))
        if groups.setdefault(unit,(ids,fixed)) != (ids,fixed):
            raise ValueError('changed metadata within a matched example')
    if not groups or any(g != required for g in seen.values()):
        raise ValueError('empty or incomplete design')
    return groups


def audit(records, required):
    units = examples(records, required)
    # Star edges per source suffice. Shared source names are typed.
    adj = {u:set() for u in units}
    owner = {}
    for u,(ids,_) in units.items():
        for key in ids:
            v = owner.setdefault(key,u)
            adj[u].add(v)
            adj[v].add(u)
    remaining = set(units)
    train, test, possible = 0,0,1
    sizes = []
    while remaining:
        stack = [remaining.pop()]
        n = 0
        fixed = set()
        while stack:
            u = stack.pop()
            n += 1
            if units[u][1] is not None:
                fixed.add(units[u][1])
            for v in adj[u]:
                if v in remaining:
                    remaining.remove(v)
                    stack.append(v)
        if len(fixed) > 1:
            raise ValueError('linked examples have conflicting commitments')
        sizes.append(n)
        if not fixed:
            possible |= possible << n
        elif 'train' in fixed:
            train += n
        else:
            test += n
    possible <<= test
    counts = tuple(k for k in range(1,len(units)) if (possible >> k) & 1)
    return Result(tuple(sorted(sizes)), train, test, counts)


def fixture(triples, fixed=None, parents=None):
    # Invented identifiers only. All three namespaces intentionally reuse labels.
    for i,(a,b,c) in enumerate(triples):
        for key in DEMO:
            yield dict(example=str(i), storm=str(a), surface=str(b), path=str(c),
                       variant=key, parents=(parents or {}).get(i,()),
                       fixed=(fixed or {}).get(i))


def scenarios():
    full = list(product(range(4), repeat=3))
    blocked = [t for t in full if len({v//2 for v in t}) == 1]
    chain = [(0,0,0),(0,1,1),(2,1,2),(3,3,2),(4,4,4)]
    yield 'full', full, {}, {}
    yield 'blocked', blocked, {}, {}
    yield 'one_bridge', blocked+[(0,2,2)], {}, {}
    yield 'chain', chain, {}, {}
    yield 'committed', chain, {0:'train'}, {}
    yield 'shared_parent', chain, {}, {0:['original'],4:['original']}


if __name__ == '__main__':
    print('design examples variants components forced_train forced_test possible_test_counts')
    for name, triples, fixed, parents in scenarios():
        records = list(fixture(triples,fixed,parents))
        value = audit(records, DEMO)
        print(name, len(triples), len(records), ','.join(map(str,value.components)),
              value.forced_train, value.forced_test,
              ','.join(map(str,value.possible_test_counts)) or 'none')
