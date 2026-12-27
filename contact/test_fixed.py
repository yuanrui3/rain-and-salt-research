"""Check small caps by literal continuation partitions and large cases by displacement sets."""
from itertools import product
from collections import Counter
from fixed_pair import reachable,key,HORIZONS,EXAMPLES,witness
from fixed_max import maxima


def check_small():
    tests=0
    for n in range(8):
        pairs=list(product(range(n+1),repeat=2))
        adj={p:[tuple(sorted((0,x+z,n))[1] for x in p) for z in (-1,0,1)] for p in pairs}
        classes={p:p[0]-p[1] for p in pairs}
        partitions=[]
        for h in range(n+1):
            assert {(p,q) for p in pairs for q in pairs if classes[p]==classes[q]}=={
                (p,q) for p in pairs for q in pairs if key(n,p,h)==key(n,q,h)}
            partitions.append(classes)
            index={}
            classes={p:index.setdefault(tuple(classes[q] for q in adj[p]),len(index)) for p in pairs}
        for p in pairs:
            frontier={p}
            for b in range(9):
                assert frontier==reachable(n,p,b)
                for h,c in enumerate(partitions):
                    assert len({c[q] for q in frontier})==len({key(n,q,h) for q in frontier})
                    tests+=1
                frontier={q for x in frontier for q in adj[x]}
    return tests


def alternative():
    # Displacements relative to the inputs. In 16 ticks no path
    # crosses a boundary further than 16 away.
    from functools import lru_cache
    @lru_cache(None)
    def offsets(a,b,c,d):
        frontier={(0,0)}
        for _ in range(16):
            frontier|={(min(b,max(-a,x+z)),min(d,max(-c,y+z))) for x,y in frontier for z in (-1,1)}
        return frontier
    hist=[Counter() for h in HORIZONS]
    first=[{} for h in HORIZONS]
    for x in range(256):
        for y in range(x,256):
            ends=offsets(*(min(16,t) for t in (x,255-x,y,255-y)))
            # For positive gaps, record the earliest ticks at which
            # monotone suffixes reduce the gap in either direction.
            codes=[set() for h in HORIZONS]
            for u,v in ends:
                a,b=x+u,y+v
                for h,s in zip(HORIZONS,codes):
                    s.add((b-a,min(a+1,h+1),min(256-b,h+1)) if b>a else (0,))
            for i,s in enumerate(codes):
                hist[i][len(s)]+=1+(x!=y)
                first[i].setdefault(len(s),(x,y))
    return [(h,max(d),f[max(d)],d[max(d)]) for h,d,f in zip(HORIZONS,hist,first)]


def check_witnesses():
    for p in EXAMPLES+tuple(p[::-1] for p in EXAMPLES)+((0,250),(0,249)):
        states=reachable(255,p,16)
        for l,h in zip(HORIZONS,HORIZONS[1:]):
            if len({key(255,q,l) for q in states})==len({key(255,q,h) for q in states}):
                continue
            a,b,z,g1,g2=witness(255,states,l,h)
            assert a in states and b in states and l<abs(z)<=h and g1!=g2
            for q,g in ((a,g1),(b,g2)):
                i,j=q
                for _ in range(abs(z)):
                    i,j=[sorted((0,t+(1 if z>0 else -1),255))[1] for t in (i,j)]
                assert i-j==g


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    print('Small cases',check_small())
    check_witnesses()
    direct=alternative()
    assert direct==list(maxima()),direct
    print('Verified maxima',direct)
    from pathlib import Path
    from budget_contrast import classes
    text=Path(__file__).with_name('FixedPair.md').read_text()
    expected=[]
    for pair in EXAMPLES:
        forward=reachable(255,pair,16)
        assert {p[::-1] for p in forward}==reachable(255,pair[::-1],16)
        cells=[f'{pair[0]}, {pair[1]}',str(len(forward))]
        for h in HORIZONS:
            size=len({key(255,q,h) for q in forward})
            cells.append(f'{size} ({(size-1).bit_length()})')
        expected.append('| '+' | '.join(cells)+' |')
    for h,k,(x,y),total in direct:
        later=classes(255,16,h)
        cells=[h,k,(k-1).bit_length(),f'{x}, {y}',total,later,(later-1).bit_length()]
        expected.append('| '+' | '.join(map(str,cells))+' |')
    assert [s for s in text.splitlines() if s.startswith('| ') and s[2].isdigit()]==expected
    print('PASS both tables')
