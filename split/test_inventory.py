"""Independent subset search and prospective capture log checks."""
from itertools import product
from pathlib import Path
from audit import DEMO, audit, fixture
from inventory import lost_counts, patterns, reconcile


def rejects(plan, incoming, required=DEMO):
    try:
        reconcile(plan, incoming, required)
    except ValueError:
        return
    raise AssertionError('invalid inventory passed')


def graphs():
    checked = 0
    for n, m in product(range(1, 4), repeat=2):
        total = n + m
        roles = {i: 'train' if i < n else 'test' for i in range(total)}
        for mask in range(1 << (n*m)):
            pairs = [(i, n+j) for i in range(n) for j in range(m)
                     if mask >> (i*m+j) & 1]
            # No shared source IDs except the explicitly planted parent links.
            parents = {i: [str(k) for k, pair in enumerate(pairs) if i in pair]
                       for i in range(total)}
            plan = [r for r in fixture([(i,i,i) for i in range(total)], roles, parents)
                    if r['variant'] == DEMO[0]]
            costs, two = [], []
            for keep in product((False, True), repeat=total):
                if any(keep[i] and keep[j] for i,j in pairs):
                    continue
                costs.append(keep.count(False))
                if any(keep[:n]) and any(keep[n:]):
                    two.append(costs[-1])
            assert lost_counts(plan, DEMO[:1]) == (min(costs), min(two, default=None))
            if pairs:
                rejects(plan, [], DEMO[:1])
            else:
                assert reconcile(plan, plan, DEMO[:1]).ready
            checked += 1
    return checked


def inventories():
    roles = {0:'train', 1:'train', 2:'test'}
    keys = (DEMO[0], DEMO[1])
    plan = [r for r in fixture([(0,0,0),(0,1,1),(2,2,2)], roles, {0:['p','q']})
            if r['variant'] in keys]
    for bits in product((False, True), repeat=6):
        incoming = [dict(r, parents=list(reversed(r['parents'])))
                    for r, keep in zip(plan, bits) if keep]
        gaps = reconcile(plan[::-1], reversed(incoming), keys[::-1])
        counts = [sum(bits[i:i+2]) for i in range(0,6,2)]
        assert gaps.complete == counts.count(2)
        assert gaps.absent == tuple(str(i) for i, c in enumerate(counts) if not c)
        assert gaps.partial == tuple(str(i) for i, c in enumerate(counts) if c == 1)
        assert gaps.ready == all(bits)
        assert gaps.missing == tuple((str(k//2), keys[k%2])
                                     for k, keep in enumerate(bits) if not keep)
    for field, value in [('storm','9'),('surface','9'),('path','9'),('parents',[]),
                         ('parents',['p','q','r']),('parents',['p','p']),
                         ('fixed','test'),('fixed',None),('example','9'),
                         ('variant','9'),('example',' '),('variant',False),('score',1)]:
        rejects(plan, [dict(plan[0], **{field:value})], keys)
    for bad in [None, {}, {k:v for k,v in plan[0].items() if k != 'storm'}]:
        rejects(plan,[bad],keys)
    rejects(plan, plan+[plan[0]], keys)
    rejects(plan, [plan[0],plan[0]], keys)
    for role in ('test','train',None):
        rejects([dict(r,fixed=role) for r in plan], [], keys)
    rejects([dict(r,fixed=None) if r['example']=='1' else r for r in plan], [], keys)
    rejects([dict(r,parents=['q']) if r['fixed']=='test' else r for r in plan], [], keys)
    rejects(plan,[dict(plan[-1],parents=['q'])],keys)
    return 64


def joins():
    data = dict(patterns())
    valid = data['blocked']
    for k in range(len(valid)):
        gaps = reconcile(valid, valid[:k]+valid[k+1:], DEMO)
        assert gaps.complete == 15 and not gaps.ready and not gaps.absent
        assert gaps.partial == (valid[k]['example'],) and len(gaps.missing) == 1
    for k in range(16):
        gaps = reconcile(valid, [r for r in valid if r['example'] != str(k)], DEMO)
        assert gaps.complete == 15 and gaps.absent == (str(k),)
        assert not gaps.partial and len(gaps.missing) == 8 and not gaps.ready
    invalid = data['one_bridge']
    assert invalid[:128] == valid and len(invalid) == 136
    assert audit(invalid[:128], DEMO).possible_test_counts == (8,)
    assert reconcile(valid, invalid[:128], DEMO).ready
    rejects(invalid, invalid[:128])
    def unreadable():
        raise AssertionError('read arrivals before checking frozen design')
        yield
    rejects(invalid, unreadable())
    expected = {'blocked':(16,0,0,0), 'one_bridge':(17,6,1,1),
                'uneven':(5,4,2,2), 'complete':(5,6,2,None)}
    for name, plan in data.items():
        # Direct distinct-example pairs, independent of audit.examples.
        left = [r for r in plan[::8] if r['fixed'] == 'train']
        right = [r for r in plan[::8] if r['fixed'] == 'test']
        edges = sum(any(a[k] == b[k] for k in ('storm','surface','path'))
                    or bool(set(a['parents']) & set(b['parents'])) for a in left for b in right)
        assert (len(left)+len(right),edges,*lost_counts(plan,DEMO)) == expected[name]
    here = Path(__file__).resolve().parent
    lines = (here/'Inventory.md').read_text(encoding='utf8').splitlines()
    labels = ['Separate crossings', 'Additional training example',
              'Uneven parent overlap', 'Complete parent overlap']
    rows = [[x.strip() for x in line.strip('|').split('|')]
            for line in lines if line.startswith('| ')][1:]
    assert rows == [[label, *(str(x) if x is not None else 'Impossible' for x in row)]
                    for label, row in zip(labels, expected.values())]
    assert sum(2**(n*m) for n in range(1,4) for m in range(1,4)) == 682
    return expected


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    print('enumerated graphs', graphs(), 'arrival subsets', inventories())
    expected = joins()
    print('verified',len(expected),'patterns and every single record or example loss')
