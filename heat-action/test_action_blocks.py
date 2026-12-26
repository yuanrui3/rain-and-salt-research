"""Check prefix space, rank order, transition words and sequential decoding."""
from fractions import Fraction as Q
from itertools import product
from random import Random
from pathlib import Path
import action_blocks as c

f,l,n = c.F,c.L,c.N
assert (f,l,n)==(20289,2781,32)
here = Path(__file__).resolve().parent
def rows(name):
    return [[cell.strip().replace(',','') for cell in s.split('|')[1:-1]]
            for s in (here/name).read_text().splitlines() if s.startswith('| ')][2:]
summary = [tuple(map(int,r[1:])) for r in rows('ActionBlocks.md')]
assert len(summary)==4
for result,packed,line in zip(rows('Results.md'),rows('BoundaryCost.md'),summary[:3],strict=True):
    assert result[:3]==packed[:3] and tuple(map(int,packed[1:4]))==line[:3]
    assert result[3]=='yes'
assert summary[3]==(30723,245780,138763,63)
assert rows('../ordered-save/Results.md')[2][:2]==['Interleaved','138763']
assert ['2','32','0','10','30723','245780','Fits'] in rows('../grid-cover/Results.md')
for liquid,raw,packed,b in summary:
    assert 256**(b-1)<(f+liquid)**n<=256**b
cost = lambda a,b: Q(a,256**b)
for L,widths,feasible in [(2218,[45,58,58],True),(2781,[46,58,58],False),(7922,[52,58,60],True)]:
    classes = (L**n,f**n,(L+f)**n-L**n-f**n)
    assert all(256**(b-1)<a<=256**b for a,b in zip(classes,widths))
    used = sum(cost(a,b) for a,b in zip(classes,widths))
    assert (used<=1)==feasible
    if feasible:
        assert used+cost(L**n+f**n,widths[2])<=1
    else:
        assert f'{float(used):.6f}'=='1.142689'


def space(k):
    return cost(l**n-k,46)+cost(k,47)+cost((f+l)**n-l**n,58)


assert 0<c.EXTENDED<l**n and space(c.EXTENDED)<=1<space(c.EXTENDED-1)
assert f'{float(100*Q(c.EXTENDED,l**n)):.4f}'=='52.5649'
assert c.LAST+c.OTHER<=256**58
tiny = 0
for F,L in product(range(1,4),repeat=2):
    for size in range(1,6):
        words = [x for x in product(range(F+L),repeat=size) if min(x)<F]
        words.sort(key=lambda x:next(i for i,v in enumerate(x) if v<F))
        for k,x in enumerate(words):
            assert c.others_rank(x,F,L)==k
            assert c.others_unrank(k,F,L,size)==x
        tiny += len(words)
rng = Random(463)
blocks = []
for rank in (0,c.SHORT-1,c.SHORT,l**n-1):
    x = tuple(f+rank//(l**j)%l for j in reversed(range(n)))
    assert len(c.encode(x))==(46 if rank<c.SHORT else 47)
    blocks.append(x)
for i in range(n):
    for upper in (False,True):
        x = ((f+l-1 if upper else f),)*i+((f-1 if upper else 0),)+((f+l-1 if upper else 0),)*(n-i-1)
        assert len(c.encode(x))==58
        blocks.append(x)
for _ in range(200):
    low = rng.choice([0,f])
    blocks.append(tuple(rng.randrange(low,f+l) for _ in range(n)))
rng.shuffle(blocks)
data = b''.join(map(c.encode,blocks))
pos = 0
for x in blocks:
    got,pos = c.read(data,pos)
    assert got==x
assert pos==len(data)
for bad in [c.encode(x)[:-1] for x in blocks]+[(c.LAST+c.OTHER).to_bytes(58,'big')]:
    try:
        c.read(bad)
    except ValueError:
        continue
    raise AssertionError('Invalid stream accepted')
print('PASS',tiny,'small nonliquid words,',len(blocks),'ordered blocks, truncation and optimal lengthening')
