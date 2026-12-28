"""Finite lamp-time assignments for the previously selected raw records."""
from itertools import permutations,product
from functools import reduce
from operator import and_,or_
import numpy as np
from rank_time import TIMES,PIX,panels
from ring_matching import realize
from rank_count import mask,positions,surviving
from rank_repair import masks

OUTER = tuple(t for t in TIMES if t!=120)
BOTH = (OUTER,OUTER[::-1])
PERMS = tuple(permutations(OUTER))
ALL = (1<<9216)-1
MODES = ('forward_reverse_same','forward_reverse_free','permutation_same',
         'permutation_free','repeat_four','repeat_five')


def options(raw):
    blocks = [(1,3,28),(24,41,42),(21,22,29,48),(4,13,15,49,51,59,61,62),
              (5,6,8,25,26,27,32,35,52),(9,10,33,36,38,39,44,53,54)]
    center = set(map(int,raw[120,120].ravel()))
    assert all(mask(b) in center for b in blocks)
    seeds = np.array([mask(row) for row in product(*blocks)],dtype=np.uint64)
    extended = np.unique(seeds[:,None]|np.array([1<<k for k in range(64)],dtype=np.uint64))
    pool = np.setdiff1d(extended,seeds,assume_unique=True)
    constraints = set(map(int,np.unique(np.stack(list(raw.values())))))
    designs = sorted(map(positions,surviving(pool,constraints)))
    assert len(designs)==18 and designs[0]==(3,4,6,21,40,41,53)
    assert all(PIX+(x,) in designs for x in [54,60])
    return designs


def table(raw,selection):
    out = {}
    for k in range(4):
        bits = np.uint64(mask(i for i in selection if i%4==k))
        for (a,b),array in raw.items():
            packed = np.packbits((array&bits)==0,bitorder='little')
            out[k,a,b] = int.from_bytes(packed.tobytes(),'little')
    return out


def permutations_dp(T,times):
    states = {(0,0):ALL}
    for k in range(len(times)):
        nxt = {}
        for (m,n),pairs in states.items():
            for i,a in enumerate(times):
                if m>>i&1:
                    continue
                for j,b in enumerate(times):
                    if n>>j&1:
                        continue
                    key = m|(1<<i),n|(1<<j)
                    nxt[key] = nxt.get(key,0)|(pairs&T[k,a,b])
        states = nxt
    last = (1<<len(times))-1
    return states[last,last]


def repeated(T,times,n=4):
    return reduce(and_,(reduce(or_,(T[k,a,b] for a,b in product(times,repeat=2))) for k in range(n)))


def allowed(T,x,y):
    return reduce(and_,(T[k,a,b] for k,(a,b) in enumerate(zip(x,y,strict=True))))


def schedules(mode):
    choices = BOTH if mode<2 else PERMS
    return ((v,v) for v in choices) if mode%2==0 else product(choices,repeat=2)


def measure(T):
    results = [reduce(or_,(allowed(T,x,y) for x,y in schedules(k))) for k in range(4)]
    assert permutations_dp(T,OUTER)==results[3]
    for times in (OUTER,TIMES):
        value = repeated(T,times)
        # Enumerate all placements of the first history. For each lamp the
        # second history can choose any time compatible with that placement.
        half = {(k,a):reduce(or_,(T[k,a,b] for b in times)) for k in range(4) for a in times}
        assert value==reduce(or_,(reduce(and_,(half[k,a] for k,a in enumerate(x)))
                                  for x in product(times,repeat=4)))
        results.append(value)
    for i,j in [(0,1),(0,2),(1,3),(2,3),(3,4),(4,5)]:
        assert not results[i]&~results[j]
    return results


def witness(T,mode,bits,bank,choice):
    if not bits:
        return '-'
    bit = bits&-bits
    i,j = divmod(bit.bit_length()-1,96)
    if mode<4:
        x,y = next((x,y) for x,y in schedules(mode) if allowed(T,x,y)&bit)
    else:
        times = OUTER if mode==4 else TIMES
        x,y = zip(*(next((a,b) for a,b in product(times,repeat=2) if T[k,a,b]&bit) for k in range(4)))
    codes = []
    for p in choice:
        a = bank[x[p%4]][0][i][-1][p]
        b = bank[y[p%4]][1][j][-1][p]
        v = max(a[0][0],b[0][0])
        for interval in (a[1],b[1]):
            realize(v,interval)
        codes.append(v)
    def string(v):
        return ','.join(map(str,v))
    return f'{i//6},{i%6}/{j//6},{j%6} {string(x)} {string(y)} {string(codes)}'


def main():
    toy = {(k,a,b):int(a==b==0) for k,a,b in product(range(2),repeat=3)}
    assert repeated(toy,(0,1),2)==1 and permutations_dp(toy,(0,1))==0
    bank = panels()
    raw = masks(bank)
    designs = options(raw)
    special = {'first':designs[0],'six':PIX,'add54':PIX+(54,),'add60':PIX+(60,),'full':tuple(range(64))}
    results = {}
    print('record mode ambiguous first_AB_BA AB_times BA_times codes')
    for choice in sorted(set(designs)|set(special.values())):
        T = table(raw,choice)
        results[choice] = measure(T)
        for name,ids in special.items():
            if ids==choice:
                for k,r in enumerate(results[choice]):
                    print(name,MODES[k],r.bit_count(),witness(T,k,r,bank,choice))
    for k,label in enumerate(MODES):
        counts = [results[d][k].bit_count() for d in designs]
        assert all(not results[special['full']][k]&~results[d][k] for d in designs)
        assert all(not results[PIX+(p,)][k]&~results[PIX][k] for p in (54,60))
        print('summary',label,counts.count(0),min(counts),max(counts))


if __name__=='__main__':
    main()
