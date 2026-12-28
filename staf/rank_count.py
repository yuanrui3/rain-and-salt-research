"""Check seven-position covers by extending the Cartesian product of six witnesses."""
from itertools import product
import numpy as np
from rank_time import panels,PIX,TIMES


def mask(indices):
    return sum(1<<i for i in indices)


def positions(bits):
    return tuple(i for i in range(64) if int(bits)>>i&1)


def surviving(options,rows):
    for row in sorted(rows,key=lambda v:v.bit_count()):
        options = options[(options&np.uint64(row))!=0]
        if not len(options):
            break
    return {int(v) for v in options}


def main():
    blocks = [(1,3,28),(24,41,42),(21,22,29,48),(4,13,15,49,51,59,61,62),
              (5,6,8,25,26,27,32,35,52),(9,10,33,36,38,39,44,53,54)]
    assert len(set().union(*blocks))==sum(map(len,blocks))
    banks = panels()
    ends = {(t,h):np.array([[box for box,uv in p[-1]] for p in banks[t][h]])
            for t,h in product(TIMES,(0,1))}
    rows = {}
    for a,b in product(TIMES,repeat=2):
        left,right = ends[a,0],ends[b,1]
        table = np.zeros((96,96),dtype=np.uint64)
        for i in reversed(range(64)):
            table <<= 1
            table |= ((left[:,i,1,None]<right[:,i,0])|(left[:,i,0,None]>right[:,i,1]))
        rows[a,b] = set(map(int,table.ravel()))
    center = rows[120,120]
    assert all(mask(block) in center for block in blocks)
    six = np.array([mask(p) for p in product(*blocks)],dtype=np.uint64)
    ok = surviving(six,center)
    assert len(ok)==9 and mask(PIX) in ok
    singles = np.array([1<<i for i in range(64)],dtype=np.uint64)
    extended = np.unique(six[:,None]|singles)
    seven = np.setdiff1d(extended,six,assume_unique=True)
    print('choices',len(six),len(seven))
    prev = None
    for key,support,count in [('diagonal',[(t,t) for t in TIMES],24),
                              ('grid',list(rows),18)]:
        constraints = set().union(*(rows[k] for k in support))
        assert not surviving(six,constraints)
        choices = surviving(seven,constraints)
        assert len(choices)==count
        if prev is not None:
            assert choices<=prev
        prev = choices
        common = set.intersection(*(set(positions(x)) for x in choices))
        repairs = [i for i in range(64) if mask(PIX)|(1<<i) in choices]
        assert min(map(positions,choices))==(3,4,6,21,40,41,53)
        print(key,len(choices),'necessary',*sorted(common),'repair',*repairs)
        if key=='grid':
            assert len(repairs)==2 and repairs[0]==54


if __name__=='__main__':
    main()
