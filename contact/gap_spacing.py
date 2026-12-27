"""Compare sparse and dense probes for reachable wash responses."""
from itertools import combinations,product
from gap_family import closure,propagate


def records(row,probes,n,rate):
    choices = []
    for i in probes:
        choices.append(range(max(0,row[i]-1),min(n,row[i]+1)+1))
    for z in product(*choices):
        errors = [v-row[t] for t,v in zip(probes,z,strict=True)]
        if all(abs(errors[k]-errors[k-1])<=(probes[k]-probes[k-1] if rate else 1)
               for k in range(1,len(errors))):
            yield z


def midpoint(triple,probes):
    return tuple((min(row[i] for row in triple)+max(row[i] for row in triple))//2 for i in probes)


def survey(n,tables):
    configs = [(0,*extra,n) for k in range(n) for extra in combinations(range(1,n),k)]
    triples = list(combinations(tables,3))
    for rate in (False,True):
        passed = {}
        for probes in configs:
            possible = {row:set(records(row,probes,n,rate)) for row in tables}
            pairs = 0
            passed[probes] = set()
            for rows in triples:
                a,b,c = [possible[x] for x in rows]
                join = a&b&c
                pairs += bool(a&b and b&c and a&c)
                subset = [tuple(row[t] for t in probes) for row in rows]
                if not rate:
                    path,_ = propagate(subset,n,1,1)
                    assert (path is not None)==bool(join)
                    if path is not None:
                        assert path in join
                if rate or len(probes)==n+1:
                    ok = all(max(col)-min(col)<=2 for col in zip(*subset,strict=True))
                    assert ok==bool(join)
                    if ok:
                        assert midpoint(rows,probes) in join
                if join:
                    passed[probes].add(rows)
            print(n,'distance' if rate else 'fixed',''.join(map(str,probes)),len(triples),pairs,len(passed[probes]))
        if rate:
            for p,q in product(configs,repeat=2):
                if set(p)<=set(q):
                    assert passed[q]<=passed[p]
        sparse,dense = passed[configs[0]],passed[configs[-1]]
        for name,group in [('gain',dense-sparse),('loss',sparse-dense)]:
            print(name,len(group))
            if group:
                rows = min(group)
                probes = configs[-1] if name=='gain' else configs[0]
                shared = set.intersection(*(set(records(row,probes,n,rate)) for row in rows))
                print('witness',*(''.join(map(str,x)) for x in (*rows,min(shared))))


if __name__=='__main__':
    survey(2,[(0,0,0),(2,2,2),(0,1,2)])
    survey(3,sorted(closure(3,(2,3))))
