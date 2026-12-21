"""Verify scalar tables from graph connectivity, including changing-code controls."""
from decimal import Decimal,localcontext
from fractions import Fraction
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent


def classify(spans):
    # Build an explicit undirected overlap graph on history IDs.
    m = len(spans)
    assert m%2==0
    edges = [set() for _ in spans]
    for i,(a,b) in enumerate(spans):
        for j in range(i):
            u,v = spans[j]
            if max(a,u)<=min(b,v):
                edges[i].add(j)
                edges[j].add(i)
    owner = {}
    sizes = []
    for i in range(m):
        if i in owner:
            continue
        group,queue = {i},[i]
        while queue:
            j = queue.pop()
            for z in edges[j]-group:
                group.add(z)
                queue.append(z)
        owner.update(dict.fromkeys(group,i))
        sizes.append(len(group))
    direct = {i//2 for i in range(0,m,2) if i+1 in edges[i]}
    forced = {i//2 for i in range(0,m,2) if owner[i]==owner[i+1]}
    return len(sizes),max(sizes),direct,forced


def raw_cuts(vals):
    # For an interval hit by a threshold t, its low endpoint is strictly below t.
    # Remove the whole covered family in one pass at each smallest right endpoint.
    waiting = [(min(x,y),max(x,y)) for col in zip(*vals,strict=True)
               for x,y in zip(col[::2],col[1::2],strict=True)]
    assert all(x<y for x,y in waiting)
    chosen = []
    while waiting:
        t = min(y for _,y in waiting)
        chosen.append(t)
        waiting = [(x,y) for x,y in waiting if x>=t]
    return chosen


def classify_codes(pairs):
    changed = {i for i,(a,b) in enumerate(pairs) if a!=b}
    collisions = [sum(x==y for x,y in zip(col[::2],col[1::2],strict=True))
                  for col in zip(*pairs,strict=True)]
    return len(changed),len({i//2 for i in changed}),*collisions


def verify(arrivals,effects,summary):
    n = len(arrivals)//2
    spans = [(min(row),max(row)) for row in arrivals]
    components,big,direct,forced = classify(spans)
    lines = [s.split() for s in summary.splitlines()]
    def check(key,items):
        row, = [s for s in lines if s[:len(key)]==key]
        assert row[len(key):]==list(map(str,items)),key
    check(['components'],(components,big,2*n))
    check(['nights'],(n,len(direct),len(forced-direct),len(forced),n-len(forced)))
    check(['control','stable'],(0,0,len(forced),len(forced)))
    cuts = raw_cuts(arrivals)
    check(['union'],[len(cuts)])
    for tag in ('union','uniform5','uniform8','constant'):
        def code(x):
            if tag=='union':
                return sum(x>=t for t in cuts)
            size = {'uniform5':32,'uniform8':256,'constant':1}[tag]
            a,b = x.as_integer_ratio()
            return min(size-1,(size*a)//b)
        check(['control',tag],classify_codes([tuple(map(code,row)) for row in arrivals]))
    for step,rows in zip((2,10),effects,strict=True):
        def avg(group):
            total = sum((abs(rows[2*i]-rows[2*i+1]) for i in group),Fraction())
            value = total/(2*n)
            with localcontext() as ctx:
                ctx.prec = 1200
                return format(Decimal(value.numerator)/Decimal(value.denominator),'.12f')
        check(['floor',str(step)],map(avg,(direct,forced-direct,forced)))


def read(root):
    columns,effects = [],[]
    for name in ('finer.jsonl','pairs.jsonl'):
        with (root/name).open() as stream:
            column,signed = [],[]
            for i in range(1024):
                row = json.loads(next(stream))
                assert row[:2]==[i//2,'train']
                x,p,q = row[4][0]
                column.append(x)
                signed.append(Fraction(q)-Fraction(p))
            columns.append(column)
            effects.append(signed)
    return list(zip(*columns,strict=True)),effects


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    verify(*read(HERE.parent),(HERE/'stable.txt').read_text())
    print('PASS overlap graph, changed histories, collisions and signed action bounds')
