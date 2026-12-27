"""Unbounded contiguous conflict length at radius one."""
from itertools import product
from gap_unequal import check


def example(t):
    pairs = [(0,2)]+[(i%2,1-i%2) for i in range(1,t-1)]
    pairs.append((0,2) if pairs[-1]==(1,0) else (2,0))
    limits = [(1,2)]+[(1,1)]*(t-3)+[(2,1) if pairs[-1]==(0,2) else (1,2)]
    return (*zip(*pairs,strict=True),*zip(*limits,strict=True))


def valid(record,z):
    x,y,a,b = record
    assert len(z)==len(x)
    for values,steps in ((x,a),(y,b)):
        e = [v-u for v,u in zip(z,values,strict=True)]
        if max(map(abs,e))>1 or any(abs(s-t)>w for s,t,w in zip(e[1:],e[:-1],steps,strict=True)):
            return False
    return True


def count(record):
    x,y,a,b = record
    states = {}
    for k,(u,v) in enumerate(zip(x,y,strict=True)):
        nxt = {}
        for z in range(3):
            if max(abs(z-u),abs(z-v))>1:
                continue
            nxt[z] = 1 if k==0 else sum(m for p,m in states.items()
                if abs(z-p+x[k-1]-u)<=a[k-1] and abs(z-p+y[k-1]-v)<=b[k-1])
        states = nxt
    n = sum(states.values())
    if len(x)<=8:
        assert n==sum(valid(record,z) for z in product(range(3),repeat=len(x)))
    local,full,spans = check(x,y,2,1,a,b)
    assert local and full==spans==bool(n)
    return n


def main():
    print('length full prefix suffix swapped relaxed')
    for t in range(3,129):
        original = example(t)
        x,y,a,b = original
        prefix = tuple(row[:-1] for row in original)
        suffix = tuple(row[1:] for row in original)
        assert valid(prefix,(1,)*(t-1))
        assert valid(suffix,(0,)*(t-2)+(1,))
        # Every proper contiguous window is contained in one of these.
        swapped = (x,y,a[:-1]+b[-1:],b[:-1]+a[-1:])
        relaxed = (x,y,(2,)*(t-1),(2,)*(t-1))
        ns = list(map(count,(original,prefix,suffix,swapped,relaxed)))
        assert ns[0]==0 and min(ns[1:])>0
        print(t,*ns)


if __name__=='__main__':
    main()
