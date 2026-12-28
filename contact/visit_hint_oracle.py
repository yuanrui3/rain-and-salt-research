"""Direct truth tables for all one-bit partitions of four visits."""
from itertools import product

def clip(x,n):
    return max(0,min(n,x))

def ordinary(n):
    maps = {tuple(range(n+1))}
    while True:
        new = maps | {tuple(clip(t+d,n) for t in f) for d in (-1,1) for f in maps}
        if new == maps:
            return sorted(maps)
        maps = new

def columns(n,limit):
    # Each history has one column per possible visit, plus the final depth.
    # Store one index per exact truth table to avoid duplicating prefixes.
    fs = ordinary(n)
    tables = fs
    histories = [(i,) for i in range(len(fs))]
    for _ in range(4):
        outputs = {}
        extend = {}
        for i,t in enumerate(tables):
            for f in fs:
                key = bytes(f[clip(y+d,n)] for y in t for d in range(-limit,limit+1))
                extend[i,f] = outputs.setdefault(key,len(outputs))
        tables = list(outputs)
        histories = [h+(extend[h[-1],f],) for h in histories for f in fs]
    assert len(histories)==len(fs)**5
    return histories

def check(n,limit):
    rows = columns(n,limit)
    counts = {}
    for mask in product((0,1),repeat=4):
        counts[mask] = len({tuple(val for bit,val in zip(mask+(1,),row) if bit) for row in rows})
    values = {mask:max(v,counts[tuple(1-b for b in mask)]) for mask,v in counts.items()}
    print(n, limit, len(rows), min(values.values()), values[0,1,0,1], values[0,0,1,1])
    if n == 1:
        assert min(values.values()) == values[0,0,1,1] == 63
        assert values[0,1,0,1] == 75
    if n==limit:
        assert counts[1,1,1,1] == len(rows)
        for mask,v in counts.items():
            cuts=[0]+[i for i,b in enumerate(mask,1) if b]+[5]
            total=1
            for x,y in zip(cuts,cuts[1:]):
                total*=len({row[y-x-1] for row in rows})
            assert total == v
    else:
        assert counts[1,1,1,1] < len(rows)

for cap,limit in [(1,1),(2,2),(2,1)]:
    check(cap,limit)
