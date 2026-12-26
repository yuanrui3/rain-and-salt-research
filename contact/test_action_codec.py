"""Exhaustive short-chain rankings, direct response checks and invalid queries."""
from itertools import product
from action_codec import Codec
from action_count import count
from recovery_window import Transfer


def maps(n):
    for low in range(n+1):
        yield Transfer(n,0,low,0)
        for width in range(1,n-low+1):
            for start in range(n-width+1):
                yield Transfer(n,start,low,width)


cases = 0
for n in range(1,6):
    for table in product(range(2),repeat=n+1):
        for h in range(n+1):
            codec = Codec(table,h)
            assert codec.size==count(table,h)
            seen = set()
            for f in maps(n):
                r = codec.encode(f)
                seen.add(r)
                g = codec.decode(r)
                assert codec.encode(g)==r
                if f!=g:
                    # A fixed first input gives both complete response rows.
                    pairs = {tuple(range(n+1))}
                    for depth in range(h+1):
                        for w in pairs:
                            for i in range(n+1):
                                for d in (0,1):
                                    def answer(m):
                                        return table[min(n,w[m(i)]+d)]-table[w[m(0)]]
                                    assert answer(f)==answer(g)
                        pairs = {tuple(max(0,min(n,v+d)) for v in w)
                                 for w in pairs for d in (-1,1)}
            assert seen==set(range(codec.size))
            cases += 1
codec = Codec((0,1,1,3),1)
for f in maps(3):
    for x,y,d,a in product(range(4),range(4),(-1,1),(False,True)):
        u,v = [max(0,min(3,f(i)+d)) for i in (x,y)]
        expected = codec.table[min(3,v+a)]-codec.table[u]
        assert codec.query(codec.encode(f),x,y,[d],a)==expected
for args in [(-1,0,0,[],True),(codec.size,0,0,[],False),(0,0,0,[1,1],True),
             (0,0,0,[2],False),(0,0,0,[],2)]:
    try:
        codec.query(*args)
    except ValueError:
        continue
    raise AssertionError('Invalid query accepted')
print('Dense ranks and response preservation passed for',cases,'invented cases.')

for table in [(0,)*256,tuple(range(256)),tuple(i*i for i in range(256)),
              tuple((i//5)%3 for i in range(256))]:
    for h in (0,1,254):
        codec = Codec(table,h)
        assert codec.size==count(table,h)
        for i in {0,codec.size-1,codec.size//2,*codec.offset}:
            for r in (i-1,i):
                if 0<=r<codec.size:
                    assert codec.encode(codec.decode(r))==r
print('Cap 255 checks passed at start-index boundaries.')
