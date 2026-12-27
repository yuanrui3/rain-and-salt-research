"""Adaptive queries on exact integer response functions."""
from functools import lru_cache
from mixed_wash import blocks,closure
from test_local_record import site


@lru_cache(None)
def products(n):
    out = {1}
    for p in range(2,n):
        if any(p%d==0 and p//d in out for d in (2,3)):
            out.add(p)
    return sorted(out)


def recover(n,oracle):
    values = {}
    def query(i):
        if i not in values:
            values[i] = oracle(i)
        return values[i]
    low = query(0)
    w = query(n)-low
    if not w:
        return (1,0,0,low)
    a,b = 0,n
    while b-a>1:
        mid = (a+b)//2
        if query(mid)>low:
            b = mid
        else:
            a = mid
    first = b
    if w==1:
        return (1,1,first,low)
    choices = [p for p in products(n) if first+(w-1)*p<=n
               and (w-1)*p+(1 if p==1 else 2 if p%2==0 else 3)<=n]
    while len(choices)>1:
        half = (len(choices)+1)//2
        if query(first+choices[half-1])>=low+2:
            choices = choices[:half]
        else:
            choices = choices[half:]
    return choices[0],w,first,low


def run(row,expected):
    n = len(row)-1
    log = {}
    def oracle(i):
        assert 0<=i<=n and i not in log
        log[i] = row[i]
        return log[i]
    assert recover(n,oracle)==expected
    return log


def nonadaptive(n):
    for i in range(n+1):
        # A threshold at zero or n+1 denotes a constant function.
        a = tuple(int(x>=i) for x in range(n+1))
        b = tuple(int(x>=i+1) for x in range(n+1))
        assert a[:i]+a[i+1:]==b[:i]+b[i+1:] and a[i]!=b[i]


def cases(n):
    for v in range(n+1):
        yield (v,)*(n+1),(1,0,0,v)
    for p,w,t,d in blocks(n,(2,3)):
        if t<d:
            continue
        for first in range(1,t+1):
            for low in sorted({0,n-w}):
                data = bytearray([low])*first
                for j in range(1,w):
                    data.extend(bytes([low+j])*p)
                data.extend(bytes([low+w])*(n+1-len(data)))
                assert len(data)==n+1
                yield data,(p,w,first,low)


def main():
    tested = 0
    for n in range(3,17):
        nonadaptive(n)
        for row in closure(n,(2,3)):
            run(row,site(row))
            tested += 1
    print('literal',tested)
    n = 255
    nonadaptive(n)
    stats = [[0,256,0] for _ in range(3)]
    worst = {}
    for row,expected in cases(n):
        log = run(row,expected)
        assert len(log)<=15
        rec = stats[min(2,expected[1])]
        rec[:] = rec[0]+1,min(rec[1],len(log)),max(rec[2],len(log))
        if len(log)>len(worst):
            worst,which = log,expected
    print('jumps cases min max')
    for name,counts in zip(('0','1','2+'),stats,strict=True):
        print(name,*counts)
    print('stride count first floor',*which)
    print('queries',*worst)
    print('responses',*worst.values())


if __name__=='__main__':
    main()
