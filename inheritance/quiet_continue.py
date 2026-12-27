"""Full continuation maps and one additional shared update."""
from collections import defaultdict
from quiet_storage import advance
from quiet_cuts import cuts,BITS


def maps(b):
    def walk(t,base,edges):
        if t==17:
            yield base,edges
            return
        for g in (0,1):
            if b:
                y = advance(base,g<<b)
                prev = y
                kept = []
                for j,x in enumerate(edges,1):
                    v = advance(base+j,g<<b)
                    assert prev<=v<=prev+1
                    if v!=prev:
                        kept.append(x)
                    prev = v
                yield from walk(t+1,y,tuple(kept))
            else:
                yield from walk(t+1,3*base+g*4**t,())
    yield from walk(0,0,tuple(range(1,(1<<b)+1)) if b else ())


def next_hits(b,base,edges):
    if b:
        s = 1<<b
        return tuple(2*advance(base,g)<s<=2*advance(base+len(edges),g) for g in (0,s))
    return tuple(2*(3*base+g)<4**18<=2*(3*base+g+3**18) for g in (0,4**17))


def report(check=None):
    for b in BITS:
        groups = defaultdict(list)
        allmaps = set()
        for i,(row,f) in enumerate(zip(cuts(b),maps(b),strict=True)):
            keys = tuple(sorted(x for x in row if x is not None))
            out = next_hits(b,*f)
            if check:
                check(b,i,f,out)
            groups[keys].append((i,f,*out))
            allmaps.add(f)
        assert i==131071
        joint = 0
        mixed = [0]*3
        pairs = [None]*2
        for block in groups.values():
            for j in (1,2,3):
                n = len({r[j] for r in block})
                if j==1:
                    joint += n
                if n>1:
                    mixed[j-1] += len(block)
                    if j>1:
                        p = block[0][0],next(r[0] for r in block if r[j]!=block[0][j])
                        pairs[j-2] = min(p,pairs[j-2] or p)
        print(b,len(allmaps),joint,mixed[0],(joint-1).bit_length(),*mixed[1:])
        for g,p in enumerate(pairs):
            print(g,*([format(x,'017b') for x in p] if p else ['none']))


if __name__=='__main__':
    report()
