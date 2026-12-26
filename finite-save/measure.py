"""Measure every representative alternative on the same encoder intervals."""
from differences import history,delta,verify
from layout import active,order
from segments import index,stream
from lengths import bounds,witness
from field_check import peaks


def changed(initial,events,raw_edges,canonical):
    """Keep raw pairs for shading checks, but only emit canonical state changes."""
    state = [tuple(v) for v in initial]
    reached = set(state)
    cuts = []
    steps = []
    for (_,_,batch),edge in zip(events,raw_edges,strict=True):
        before = {k:canonical(*state[k]) for k,_,_ in batch}
        for k,c,j in batch:
            row = list(state[k])
            assert row[c]==j+1
            row[c] = j
            state[k] = tuple(row)
        step = []
        for k,prior in before.items():
            reached.add(state[k])
            after = canonical(*state[k])
            if after!=prior:
                step.append((k,prior,after))
        if step:
            cuts.append(edge)
            steps.append(step)
    start = [canonical(*x) for x in initial]
    return cuts,steps,reached,history(start,steps)


def counts(records):
    allowed = active(records)
    selected = [records[i][1] for i in allowed]
    unique = 1
    for a,b in zip(selected,selected[1:]):
        sign = order(a,b)
        if sign>0:
            raise ValueError('Reconstruction order reversed')
        unique += int(sign<0)
    return len(records)-len(allowed),unique


def measure(cuts,events,rows,tables,fields):
    """Reuse interval membership checks when only the reconstructions change."""
    first = tables[0]
    edges = [e for e,h in first]
    for table in tables:
        assert len(table)==len(edges)
        assert all(order(e,x)==0 for (e,h),x in zip(table,edges,strict=True))
    ref,encode = index(cuts),index(edges)
    ref_after,enc_after = index(cuts,True),index(edges,True)
    centers = [[ref(h) for e,h in table] for table in tables]
    best = [None]*len(tables)
    zero = [False]*len(tables)
    failures = [[] for table in tables]
    comparisons = [set() for table in tables]
    used = set()
    for ordinal,(l,r,i,j) in enumerate(stream(cuts,first)):
        if ordinal:
            assert ref_after(l)==i and enc_after(l)==j
        assert ref(r)==i and encode(r)==j
        used.add(j)
        for t,saved in enumerate(centers):
            k = saved[j]
            changes = delta(events,i,k)
            verify(rows,events,i,k,changes)
            comparisons[t].update(changes.values())
            d = len(changes)
            if d>2:
                if ordinal:
                    failures[t].append((l,r))
                else:
                    zero[t] = True
            if best[t] is None or d>best[t][0]:
                x = witness(l,r)
                assert ref((x,x))==i and encode((x,x))==j
                best[t] = d,ordinal,j,x
    assert sorted(used)==active(first)
    return [(best[t],zero[t],failures[t],bounds(failures[t]),peaks(fields,comparisons[t]))
            for t in range(len(tables))]
