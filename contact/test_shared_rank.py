"""Compare decoded tiles with independently sorted function tables."""
from itertools import product
from test_shared_wash import actual
from shared_rank import Tile


def key(pair):
    local = []
    label,index = 0,2
    for i,row in enumerate(pair):
        jump = [x for x in range(1,len(row)) if row[x]>row[x-1]]
        if not label and len(jump)>=2:
            label,index = jump[1]-jump[0],i
        local.append((len(jump),jump[0] if jump else 0,row[0]))
    return label,index,local


def realize(n,item):
    p,w,t,low = item
    return tuple(low+sum(x>=t+j*p for j in range(w)) for x in range(n+1))


def reject(fn,x):
    try:
        fn(x)
    except ValueError:
        return
    raise AssertionError(x)


def main():
    for n in range(3,8):
        rows = set()
        for k in range(5):
            for word in product((2,3),repeat=k):
                rows.update(product(actual(n,word),repeat=2))
        tile = Tile(n,2)
        assert tile.total==len(rows)
        for i,pair in enumerate(sorted(rows,key=key)):
            codes = tile.decode(i.to_bytes(tile.bytes,'big'))
            assert tuple(realize(n,v) for v in codes)==pair
            assert tile.rank(codes)==i
        print('PASS',n,len(rows))
    t = Tile(255,2)
    z = (1,0,0,0)
    for bad in [(2,2,1,0),(1,1,0,0),(1,0,1,0),(1,2,255,0),(1,2,1,254),(1,1,1.5,0)]:
        reject(t.rank,((1,2,1,0),bad))
    reject(t.rank,((2,128,1,0),z))
    reject(t.rank,((5,2,1,0),z))
    reject(t.rank,(z,))
    for bad in (bytes(t.bytes-1),bytes(t.bytes+1),t.total.to_bytes(t.bytes,'big'),b'\xff'*t.bytes):
        reject(t.decode,bad)
    print('PASS invalid rows, mixed strides, lengths and unused ranks')


if __name__=='__main__':
    main()
