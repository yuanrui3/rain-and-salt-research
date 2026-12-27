"""Explicit graph and table comparison independent of aggregate counting."""
from collections import Counter,defaultdict
from marked_sequence import shapes,aggregate
from test_marked import closure


def audit(n,limit):
    ordinary,_ = closure(n,1)
    tables = ordinary
    span = 2*n+1
    for k in range(limit+1):
        if k:
            old = set(forms)
            tables = {tuple(s[min(n,max(0,x+d))] for x in f for d in range(-n,n+1))
                      for s in ordinary for f in tables}
        forms = defaultdict(set)
        for f in tables:
            assert tuple(n-x for x in f[::-1]) in tables
            floor = min(f)
            form = tuple(x-floor for x in f)
            forms[form].add(floor)
        by_width = Counter()
        recovered = set()
        for form,floors in forms.items():
            h = max(form)
            by_width[h] += 1
            assert floors==set(range(n-h+1))
            if k and h:
                edges = [form[j:j+span].index(1)-n-1 for j in range(0,len(form),span)]
                prior = tuple(max(edges)-v for v in edges)
                shift = max(edges)
                assert prior in old and max(prior)-n<=shift<=n-h
                key = h,prior,shift
                assert key not in recovered
                recovered.add(key)
        assert [by_width[j] for j in range(n+1)]==shapes(n,k)
        assert len(tables)==sum(aggregate(n,k))
        if k:
            assert recovered=={(h,f,s) for h in range(1,n+1) for f in old
                               for s in range(max(f)-n,n-h+1)}


if __name__=='__main__':
    for n in range(5):
        audit(n,3 if n<=2 else 2)
