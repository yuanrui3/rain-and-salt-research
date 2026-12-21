"""Compare circular arcs to a direct nearest-neighbour rounding oracle."""
from fractions import Fraction as F
from pathlib import Path
from math import floor
from phase import measure,replay


def oracle(brackets,b):
    d = 1<<b
    def check(p,valid):
        def near(x):
            j = floor(x*d)
            # Since 0 <= p < 1, these include both neighbours of x.
            grid = [(k+p)/d for k in (j-1,j,j+1)]
            q = min(grid,key=lambda v:(abs(v-x),-v))
            return max(0,min(q,1))
        assert valid==[near(l)<t<=near(h) for l,t,h in brackets]
    return check


def run(nights,indices):
    levels = sorted({F(x) for pair in nights for arm in pair for x in arm})
    assert sorted(set(indices))==indices and 0<indices[0]<=indices[-1]<len(levels)
    for name in ('middle','upper'):
        brackets = []
        for i in indices:
            l,h = levels[i-1:i+1]
            brackets.append((l,(l+h)/2 if name=='middle' else h,h))
        for b in range(12,25):
            zero,length,exists,always = measure(brackets,b,oracle(brackets,b))
            shifted,changes,merged = replay(nights,brackets,b)
            assert zero==(shifted==0)
            assert not zero or (changes,merged)==(2,0)
            if name=='middle' and b==24:
                assert always
            yield name,b,int(zero),shifted,changes,merged,length,int(exists),int(always)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    from stable_score import load,ROOT
    previous = Path(__file__).with_name('changes.txt').read_text().splitlines()
    row, = [line.split() for line in previous if line.startswith('31 ')]
    indices = list(map(int,row[-1].split(',')))
    assert len(indices)==30
    for record in list(run(load(ROOT,512)[0],indices)):
        print(*record)
