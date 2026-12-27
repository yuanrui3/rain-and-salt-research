"""Literal table oracle and rejected noncanonical data."""
from itertools import product
from mixed_wash import closure
from test_shared_wash import actual
from test_shared_rank import realize,reject
from local_record import Record,check


def site(row):
    jumps = [i for i in range(1,len(row)) if row[i]!=row[i-1]]
    return (jumps[1]-jumps[0] if len(jumps)>1 else 1,len(jumps),jumps[0] if jumps else 0,row[0])


def exhaust(n,m):
    r = Record(n,m)
    tables = sorted(closure(n,(2,3)))
    codes = {t:site(t) for t in tables}
    pairs = set()
    if m==3:
        for k in range(5):
            for word in product((2,3),repeat=k):
                pairs.update(product(actual(n,word),repeat=2))
    seen = set()
    for tile in product(tables,repeat=m):
        rows = tuple(codes[t] for t in tile)
        if m==3 and not any(tile[:i]+tile[i+1:] in pairs for i in range(3)):
            reject(r.encode,rows)
            continue
        buf = check(r,rows)
        assert buf not in seen
        seen.add(buf)
        assert tuple(realize(n,v) for v in r.decode(buf))==tile
    print('PASS',n,m,len(seen))


def main():
    for n in range(3,7):
        exhaust(n,2)
    for n in (3,4):
        exhaust(n,3)
    for m in (1,2,3,4,8,16,64):
        r = Record(255,m)
        reject(r.decode,bytes(r.size-1))
        reject(r.decode,bytes(r.size+1))
        bad = [r.one.total<<r.b]
        if m>1:
            bad.extend((1<<(r.a+r.b),r.rest.total))
        if m==3:
            bad.append(3<<(r.a+r.b))
        if r.bits%8:
            bad.append(1<<r.bits)
        for v in bad:
            reject(r.decode,v.to_bytes(r.size,'big'))
    reject(Record(255,4).encode,((1,2,1,0),(2,2,1,0))*2)
    print('PASS lengths, aliases, padding, ranks, labels and incompatible products')


if __name__=='__main__':
    main()
