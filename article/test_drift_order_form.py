"""Check exact basis rank, orthogonality, direct witnesses and archived counts."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations
from drift_order_form import analyze,indicators,diagonalize,inertia,product,HERE,get_fields


def rank(columns):
    pivots = {}
    for vector in columns:
        v = vector.copy()
        while v:
            i = min(v)
            if i not in pivots:
                pivots[i] = {j:w/v[i] for j,w in v.items()}
                break
            scale = v[i]
            for j,w in pivots[i].items():
                v[j] = v.get(j,0)-scale*w
                if not v[j]:
                    del v[j]
    return len(pivots)


def verify(pairs):
    keys,g,cols,diag = analyze(pairs)
    assert len(cols)==rank(cols)==len(keys)
    # Independently evaluate the transformed matrix as signed outer products
    # of schedule increments. Zero-output columns need no special tolerance.
    basis = [{keys[j]:v for j,v in col.items()} for col in cols]
    gram = Counter()
    for a,b in pairs:
        for sign,row in [(-1,a),(1,b)]:
            active = {}
            for i,column in enumerate(basis):
                e,f,l,h = (column.get(k,0) for k in row)
                x = (l-e)-(h-f)
                if x:
                    active[i] = x
            for i,x in active.items():
                for j,y in active.items():
                    gram[i,j] += sign*x*y
    assert all(not v for (i,j),v in gram.items() if i!=j)
    assert [gram[i,i] for i in range(len(keys))]==diag
    return keys,g,diag


def control():
    for n,g,expected in [(3,{},(0,0,3)),(2,{(1,0):3,(0,1):3},(1,1,0)),
                         (2,{(0,0):-5,(1,1):1},(1,1,0)),
                         (2,{(i,j):1 for i in range(2) for j in range(2)},(1,0,1))]:
        u,v = diagonalize(n,g)
        assert rank(u)==n and inertia(v)==expected
        for i,x in enumerate(u):
            for j,y in enumerate(u):
                assert product(g,x,y)==(v[i] if i==j else 0)


def run():
    control()
    _,support,arms = get_fields(True)
    pairs = list(zip(*arms,strict=True))
    counts = Counter()
    for pair in pairs:
        keys,g,d = verify([pair])
        counts[inertia(d)] += 1
    rows = (HERE/'drift-order-form.txt').read_text().splitlines()[1:]
    assert {tuple(map(int,r[1:4])):int(r[4]) for r in map(str.split,rows) if r[0]=='class'}==counts
    totals = Counter()
    for (p,n,z),k in counts.items():
        totals[p,n]+=k
    assert totals=={(0,0):136,(1,0):14,(0,1):4,(1,1):10}
    keys,g,d = verify(pairs)
    assert inertia(d)==(22,13,154) and len(keys)==189
    assert f'pool 22 13 154 keys 189 nonzero_entries {len(g)}' in rows
    for sign in (-1,1):
        ids,score = indicators(keys,g,pairs,sign)
        j = int(ids)
        assert f'indicator {sign} {j} {score}' in rows
        for i,k in enumerate(keys[:j+1]):
            def delta(row):
                return (int(row[2]==k)-int(row[0]==k))-(int(row[3]==k)-int(row[1]==k))
            total = sum(delta(b)**2-delta(a)**2 for a,b in pairs)
            assert (total==score if i==j else sign*total<=0)
        gate,code = keys[j]
        assert f'key {j} {gate.hex()} {code}' in rows
        assert score==sign and gate>0 and code>0


if __name__=='__main__':
    run()
