"""Exact fixed-coordinate design across a finite grid of reading times."""
from itertools import product
from pathlib import Path
import numpy as np
from rank_time import panels, TIMES, PIX
from ring_ranks import compact,smallest,lower
from ring_unlabelled import compatible,certify

BITS = np.left_shift(np.uint64(1),np.arange(64,dtype=np.uint64))


def encode(positions):
    return sum(1<<int(x) for x in positions)


def decode(mask):
    v = int(mask)
    return frozenset(i for i in range(64) if (v>>i)&1)


def scalar(uv):
    lo,hi = uv
    return ((510*lo.numerator+lo.denominator)//(2*lo.denominator),
            (510*hi.numerator+hi.denominator)//(2*hi.denominator))


def masks(banks):
    # Two independent encodings: endpoints from the panel code, and
    # membership from integer fractions with separate bit packing.
    ends = {}
    for t,h in product(TIMES,(0,1)):
        cells = [row[-1] for row in banks[t][h]]
        a = np.array([[box for box,uv in row] for row in cells])
        b = np.array([[scalar(uv) for box,uv in row] for row in cells])
        assert np.array_equal(a,b)
        ends[t,h] = a,b
    result = {}
    for s,t in product(TIMES,repeat=2):
        x,u = ends[s,0]
        y,v = ends[t,1]
        diff = (x[:,None,:,0]>y[:,:,1])|(x[:,None,:,1]<y[:,:,0])
        mask = np.sum(BITS*diff,axis=2,dtype=np.uint64)
        sep = np.maximum(u[:,None,:,0],v[:,:,0])>np.minimum(u[:,None,:,1],v[:,:,1])
        packed = np.packbits(sep,axis=2,bitorder='little').view('<u8').reshape(96,96)
        assert np.array_equal(mask,packed)
        result[s,t] = mask
    return result


def optimum(raw):
    assert raw and all(raw)
    rows = compact(raw)
    x = smallest(rows)
    assert all(r.intersection(x) for r in raw)
    proof = lower(rows,len(x))
    print('bound',proof)
    # Count covers of the certified minimum size by branching on the first
    # selected member of the first outstanding clause.
    def visit(open_rows,chosen,blocked):
        if not open_rows:
            assert len(chosen)==len(x)
            yield tuple(sorted(chosen))
            return
        if len(chosen)==len(x):
            return
        for p in sorted(open_rows[0]-blocked):
            rest = [r for r in open_rows if p not in r]
            yield from visit(rest,chosen+[p],blocked)
            blocked = blocked|{p}
    answers = list(visit(rows,[],set()))
    assert len(answers)==len(set(answers)) and min(answers)==x
    print('size',len(x),'count',len(answers),'first',*x)
    return sorted(answers)


def score(items,positions):
    mask = np.uint64(encode(positions))
    missed = np.array([(a&mask)==0 for a in items.values()])
    return int(missed.sum()),int(missed.any(axis=0).sum())


def verify(items,banks,chosen,base=()):
    allpos = base+chosen
    assert score(items,allpos)==(0,0)
    for p in chosen:
        kept = [i for i in allpos if i!=p]
        bits = np.uint64(encode(kept))
        for (a,b),m in items.items():
            misses = np.argwhere((m&bits)==0)
            if len(misses):
                i,j = map(int,misses[0])
                x,y = banks[a][0][i][-1],banks[b][1][j][-1]
                assert not compatible([x[p]],[y[p]])
                certify([x[q] for q in kept],[y[q] for q in kept])
                print('drop',p,a,b,*divmod(i,6),*divmod(j,6))
                break
        else:
            raise AssertionError('redundant position')


def clauses(items):
    return [decode(m) for m in np.unique(np.stack(list(items.values())))]


def main():
    assert encode(range(64))==int(BITS.sum())==2**64-1
    assert decode(BITS[-1])=={63} and not decode(0)
    assert compact([set(),{3}])==(frozenset(),)
    banks = panels()
    grid = masks(banks)
    for line in Path(__file__).with_name('rank-time.txt').read_text().splitlines()[1:]:
        a,b,key,count,*_ = line.split()
        if key in ('six','full'):
            saved = PIX if key=='six' else tuple(range(64))
            assert score({0:grid[int(a),int(b)]},saved)[0]==int(count)
    central = {(120,120):grid[120,120]}
    diag = {k:v for k,v in grid.items() if k[0]==k[1]}
    print('central')
    prior = optimum(clauses(central))
    assert prior[0]==PIX and len(prior)==9
    for z in prior:
        print('transfer',*z,*score(grid,z))
    print('extension')
    extra = optimum([r for r in clauses(grid) if not r.intersection(PIX)])
    verify(grid,banks,extra[0],PIX)
    size = len(PIX)
    for name,items in [('diagonal',diag),('grid',grid)]:
        rows = clauses(items)
        print(name,'distinct',len(rows))
        results = optimum(rows)
        x = results[0]
        verify(items,banks,x)
        assert size<=len(x)<=len(PIX)+len(extra[0])
        size = len(x)
        for kind,k in [('site',16),('lamp',4)]:
            print(name,kind)
            groups = [i//4 if kind=='site' else i%4 for i in range(64)]
            selected = optimum([{groups[i] for i in r} for r in rows])[0]
            assert all(0<=g<k for g in selected)
            assert score(items,[i for i,g in enumerate(groups) if g in selected])==(0,0)


if __name__=='__main__':
    main()
