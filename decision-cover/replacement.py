"""Exact synthetic changes of planner at the forecast-member level."""
from collections import Counter
from itertools import product

PARTS = ((0,0,0),(0,0,1),(0,1,0),(0,1,1),(0,1,2))
WEIGHTS = ((1,2,3),(3,2,1),(2,2,3),(1,3,5))
TABLES = tuple(product(range(4),repeat=3))
MASKS = range(8)


def choice(w,t):
    # Each entry holds the two success bits of one member.
    scores = [sum(w)] + [2*sum(m for m,x in zip(w,t) if x & bit) for bit in (1,2)]
    return scores.index(max(scores))


def valid(t,parts):
    return all(p[i]!=p[j] or not ((t[i]^t[j]) & bit)
               for bit,p in zip((1,2),parts) for i in range(3) for j in range(i))


def links(a,b,parts,strict):
    edges = {(i,j) for bit,p in zip((1,2),parts)
             for i in range(3) for j in range(i)
             if p[i]==p[j] and (strict or (a[i]^b[i]) & bit)}
    return {m for m in MASKS if all(((m>>i) ^ (m>>j)) & 1 == 0 for i,j in edges)}


def check(w):
    counts = {k:Counter() for k in ('nested','crossed')}
    win = {t:choice(w,t) for t in TABLES}
    cost = [sum(x for i,x in enumerate(w) if m>>i & 1) for m in MASKS]
    example = None
    for p,q in product(PARTS,repeat=2):
        crossed = p!=q and len(set(p))==len(set(q))==2
        c = counts['crossed' if crossed else 'nested']
        feasible = {t for t in TABLES if valid(t,(p,q))}
        for a,b in product(sorted(feasible),repeat=2):
            c['total'] += 1
            mixed = [tuple(b[i] if m>>i & 1 else a[i] for i in range(3)) for m in MASKS]
            allowed = links(a,b,(p,q),False)
            strict = links(a,b,(p,q),True)
            assert strict <= allowed == {m for m in MASKS if mixed[m] in feasible}
            # Independent enumeration in output space, no mask costs or links.
            finals = [t for t in feasible if all(z in (x,y) for x,y,z in zip(a,b,t))]
            assert set(finals)=={mixed[m] for m in allowed}
            oracle = min(sum(v for v,x,z in zip(w,a,t) if x!=z)
                         for t in finals if win[t]==win[b])
            dest = {m for m in MASKS if win[mixed[m]]==win[b]}
            loose,fwd,tight = [min(cost[m] for m in dest.intersection(s))
                               for s in (MASKS,allowed,strict)]
            assert loose<=fwd==oracle<=tight
            if win[a]==win[b]:
                assert tight==0
                continue
            c['changed'] += 1
            rev = min(sum(w)-cost[m] for m in allowed if win[mixed[m]]==win[a])
            c['under'] += loose<fwd
            c['over'] += fwd<tight
            c['both'] += loose<fwd<tight
            c['cheaper'] += fwd<rev
            c['dearer'] += fwd>rev
            c['equal'] += fwd==rev
            c['third'] += any(win[t] not in (win[a],win[b]) for t in finals)
            if example is None:
                for i,j in product(sorted(dest & allowed),sorted(allowed-dest)):
                    if i&j==i:
                        example = (p,q,a,b,i,j,[win[mixed[m]] for m in (0,i,j,7)])
                        break
    for c in counts.values():
        assert c['cheaper']==c['dearer']
        assert c['equal']+2*c['cheaper']==c['changed']
    return counts,example


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    keys = 'total changed under over both cheaper equal third'.split()
    expected = {
        (1,2,3): ((11920,7738,2578,820,33,1535,4668,1892),(1536,994,764,568,368,45,904,8)),
        (2,2,3): ((11920,7742,2519,850,36,1597,4548,2158),(1536,1000,730,592,366,28,944,0)),
        (1,3,5): ((11920,7760,2601,840,37,617,6526,596),(1536,1002,774,616,406,29,944,8)),
    }
    assert [choice((1,2,3),t) for t in ((0,2,0),(0,2,2),(0,0,2),(2,0,2))]==[0,2,0,2]
    for w in WEIGHTS:
        counts,example = check(w)
        assert counts==check(w[::-1])[0]
        assert tuple(tuple(c[k] for k in keys) for c in counts.values())==expected[tuple(sorted(w))]
        for label,c in counts.items():
            print(w,label,dict(c))
        print('nonmonotone',example)
