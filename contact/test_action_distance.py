"""Check shortest witnesses by explicit simulation on invented tables."""
from itertools import product
from action_distance import witness
from action_probe import first_full
from horizon_distance import full_horizon

examples = {}
for n in range(1,8):
    for table in product(range(2),repeat=n+1):
        answer = witness(table)
        if answer is None:
            assert first_full(table) is None and len(set(table))==1
            continue
        pair,word = answer
        h = len(word)
        assert first_full(table)==h
        e = full_horizon(table)
        examples.setdefault((h>e)-(h<e),(table,h,e))
        def responds(i,steps):
            for d in steps:
                i = max(0,min(n,i+d))
            return table[min(n,i+1)]-table[i]
        for length in range(h):
            for shorter in product((-1,1),repeat=length):
                assert responds(pair[0],shorter)==responds(pair[1],shorter)
        assert responds(pair[0],word)!=responds(pair[1],word)
print('Binary tables through cap seven passed.',examples)
for table,h,e in [((0,0,0,1),1,2),((0,1,1,1,0,1),2,1)]:
    assert first_full(table)==h and full_horizon(table)==e
