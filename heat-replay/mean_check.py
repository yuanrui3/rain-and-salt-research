"""Independent integration by timestamp within each fixed encoder bin."""
from collections import defaultdict
from fractions import Fraction as Q
from midpoint import losses


def integrate(edges,groups,initial,table,n):
    # Traverse each original byte pair by integer label. A change in both
    # components at one time contributes a single cut for that observation.
    words = [int(j)*256+int(f) for j,f in initial]
    pointer = 0
    next_bin = 0
    totals = [Q(0),Q(0)]
    runs = [defaultdict(list),defaultdict(list)]
    for heat in edges[1:]:
        if heat==Q(next_bin+1,n):
            for i,records in enumerate(runs):
                totals[i] += losses(Q(next_bin,n),heat,records.values())[0]
                records.clear()
            next_bin += 1
            continue
        before = {}
        for k,c,j in groups[pointer][2]:
            before.setdefault(k,words[k])
            assert divmod(words[k],256)[c]==j+1
            words[k] -= (256,1)[c]
        for k,old in before.items():
            runs[0][k].append(heat)
            if table[old]!=table[words[k]]:
                runs[1][k].append(heat)
        pointer += 1
    assert next_bin==n and pointer==len(groups)
    return totals
