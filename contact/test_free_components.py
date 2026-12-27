"""Validate every rejected prefix on separately reconstructed signed differences."""
from itertools import combinations
from collections import defaultdict
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import numpy as np
import free_components as fc
from test_phase_channels import reconstruct,membership


def verify():
    with redirect_stdout(StringIO()):
        data = reconstruct()
    _,shift,joint = membership(data,[0,1,2,3])
    panels = {s for s in combinations(range(16),8) if sum(1<<j for j in s) in shift}
    assert len(panels)==144 and joint<=shift
    assert sum(sum(1<<j for j in s) in joint for s in panels)==139
    values = {(seed,d):{z:q[19+d+z]-q[18+d+z] for z in range(-2,3)}
              for seed,q in data.items() for d in range(-16,17)}
    pairs = list(combinations(values,2))
    routes = ((0,-1,-2),(0,-1,0,1),(0,1,2))
    tree = defaultdict(set)
    def certify(k,cost,sites,prefix,idx):
        assert sites in panels and 0<=idx<3*len(pairs)
        assert len(prefix)<=8 and all(1<=m<=15 and m.bit_count()<=2 for m in prefix)
        group = tree[k,cost,sites]
        assert prefix not in group
        group.add(prefix)
        arm,j = divmod(idx,len(pairs))
        a,b = pairs[j]
        assert k==1 or a[1]!=b[1]
        for z in routes[arm]:
            diff = values[a][z]!=values[b][z]
            count = 0
            for pos,i in enumerate(sites):
                if pos>=len(prefix):
                    count += int(diff[i].any())
                else:
                    count += int(any(prefix[pos]&(1<<ch) and diff[i,ch] for ch in range(4)))
            assert count<=1
    results = fc.search(certify)
    lines = Path(__file__).with_name('FreeComponents.md').read_text().splitlines()
    # Number of completions by scalar budget, allowing every nonempty 4-bit mask.
    ways = {(0,0):1}
    for n in range(1,9):
        for cost in range(10):
            ways[n,cost] = sum(ways.get((n-1,cost-m.bit_count()),0) for m in range(1,16))
    for k,name in enumerate(('shift','joint')):
        for budget in (8,9):
            assert not results[k,budget]
            for sites in panels:
                rejected = tree[k,budget,sites]
                total = 0
                for p in rejected:
                    assert all(p[:i] not in rejected for i in range(len(p)))
                    available = budget-sum(m.bit_count() for m in p)
                    completions = ways[8-len(p),available]
                    assert completions>0
                    total += completions
                assert total==ways[8,budget]
            assert lines.count(f'| {name} | {budget} | {144*ways[8,budget]} | 0 | 0 |')==1
    # Positive control uses direct output projection and checks the two labels.
    sites,masks = fc.TEN
    assert sites==(0,1,2,3,4,5,13,15) and masks==(9,8,8,8,10,8,8,8)
    for a,b in pairs:
        strong = set()
        for z in range(-2,3):
            diff = values[a][z]!=values[b][z]
            if sum(bool(diff[i,3] or (i==0 and diff[i,0]) or
                        (i==4 and diff[i,1])) for i in sites)>=2:
                strong.add(z)
        assert all(strong.intersection(path) for path in routes)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
