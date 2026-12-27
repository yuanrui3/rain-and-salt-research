"""Independent exhaustive small cases, capacity witnesses and byte checks."""
from collections import defaultdict
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
from random import Random
import count_blocks as c
from action_blocks import F,L,N,SHORT,encode as original


def invalid(fn,*args):
    try:
        fn(*args)
    except ValueError:
        return
    raise AssertionError("accepted invalid input")


def fixtures():
    for f,l in [(1,1),(1,2),(2,1),(2,3)]:
        for n in range(1,6):
            order = defaultdict(int)
            for block in product(range(f+l),repeat=n):
                k = sum(x<f for x in block)
                i = order[k]
                assert c.rank(block,f,l)==(k,i)
                assert c.restore(k,i,n,f,l)==block
                order[k] += 1
            assert tuple(order[k] for k in range(n+1))==c.sizes(n,f,l)
    for base,cap in [(2,4),(3,3),(5,2)]:
        for masses in product(range(1,5),repeat=3):
            def price(widths):
                return max(Q(base**j,v) for j,v in zip(widths,masses))
            all_costs = [price(w) for w in product(range(cap+1),repeat=3)
                         if sum(m*base**(cap-j) for m,j in zip(masses,w))<=base**cap]
            t,w = c.minimax(masses,cap,base)
            assert t==price(w)==min(all_costs)
    invalid(c.minimax,(7,10),4,2)


def archive():
    # Build cardinalities by repeated one-position expansion.
    counts = [1]
    for _ in range(N):
        counts = [L*v+F*u for v,u in zip(counts+[0],[0]+counts)]
    assert tuple(counts)==c.COUNTS and sum(counts)==(F+L)**N
    t = Q(256**52,counts[6])
    assert t==c.RATIO
    before = [max(i for i in range(59) if 256**i<t*m) for m in counts]
    occupied = lambda widths: sum(v*256**(58-w) for v,w in zip(counts,widths))
    assert occupied(before)>256**58>=occupied(c.WIDTH)
    assert all(256**w<=m*t<256**(w+1) or (w==58 and 256**w<=m*t)
               for m,w in zip(counts,c.WIDTH))
    assert all(0<=w-((m-1).bit_length()+7)//8<=1 for m,w in zip(counts,c.WIDTH))
    ends = sorted((c.START[k]*256**(58-w),(c.START[k]+counts[k])*256**(58-w))
                  for k,w in enumerate(c.WIDTH))
    assert ends[0][0]==0 and ends[-1][1]<256**58
    assert all(a[1]==b[0] for a,b in zip(ends,ends[1:]))
    invalid(c.read,bytes([255])*58)
    invalid(c.encode,[False]*32)
    invalid(c.encode,[0]*31)
    rng = Random(2811)
    blocks = []
    for k,m in enumerate(counts):
        invalid(c.restore,k,m)
        for i in (0,1,m//2,m-2,m-1,rng.randrange(m)):
            raw = (c.START[k]+i).to_bytes(c.WIDTH[k],'big')
            block,end = c.read(raw)
            assert end==len(raw) and c.encode(block)==raw
            assert sum(x<F for x in block)==k
            invalid(c.read,raw[:-1])
            blocks.append(block)
    rng.shuffle(blocks)
    stream = b''.join(map(c.encode,blocks))
    pos = 0
    for block in blocks:
        recovered,pos = c.read(stream,pos)
        assert recovered==block
    assert pos==len(stream)
    print('PASS mixed ranks, 192 exhaustive width optimizations, adjacent prefix ranges and 198 blocks')
    note = Path(__file__).with_name('CountBlocks.md').read_text()
    for widths in (before,c.WIDTH):
        assert f"{occupied(widths)/256**58:.6f}" in note
    assert 2**25767<t**2000<2**25769
    recovered = []
    for line in note.split('| k | Bytes |')[1].splitlines()[2:]:
        if not line:
            break
        span,width = [x.strip() for x in line.strip('|').split('|')]
        nums = list(map(int,span.split('–')))
        assert nums[0]==len(recovered)
        recovered.extend([int(width)]*(nums[-1]-nums[0]+1))
    assert tuple(recovered)==c.WIDTH
    for i,mask in enumerate((lambda x,y:y>=16,lambda x,y:0<y<31 and x<20 or y==31 and (x<8 or x>=20))):
        grid = [[0 if mask(x,y) else F for x in range(32)] for y in range(32)]
        actual = []
        for scan in (grid,list(zip(*grid))):
            for coder in (original,c.encode):
                actual.append(sum(len(coder(block)) for block in scan))
        assert actual==([1664,1680,1856,1792] if i==0 else [1844,1845,1856,1736])
        assert all(f'{v:,}' in note for v in actual)
    print('PASS width table, exact redundancy rounding and both traversals of two grids')


def bonus():
    filled = sum(v*256**(58-w) for v,w in zip(c.COUNTS,c.WIDTH))
    for k,w in enumerate(c.WIDTH):
        assert filled+255*c.COUNTS[k]*256**(58-w)>256**58
    def used(n):
        return n*256**12+(c.COUNTS[0]-n)*256**11+sum(
            c.COUNTS[k]*256**(58-c.WIDTH[k]) for k in range(1,33))
    assert used(c.BONUS)<=256**58<used(c.BONUS+1)
    note = Path(__file__).with_name('CountBlocks.md').read_text()
    for n in (c.BONUS,SHORT):
        assert f'{100*n/c.COUNTS[0]:.4f}%' in note
    blocks = [c.restore(0,r) for r in (c.BONUS-1,c.BONUS,0,c.COUNTS[0]-1)]
    for k in range(1,33):
        blocks.extend([c.restore(k,0),c.restore(k,c.COUNTS[k]-1)])
    words = [c.liquid_first(block) for block in blocks]
    assert [len(w) for w in words[:4]]==[46,47,46,47]
    assert int.from_bytes(words[1],'big')==c.BONUS*256
    assert int.from_bytes(words[-1],'big')+1==used(c.BONUS)
    stream = b''.join(words)
    pos = 0
    for word,block in zip(words,blocks):
        actual,end = c.read_liquid_first(stream,pos)
        assert actual==block and end==pos+len(word)
        invalid(c.read_liquid_first,word[:-1])
        pos=end
    invalid(c.read_liquid_first,used(c.BONUS).to_bytes(58,'big'))
    for value,expected in ((F,1664),(F+L-1,1680)):
        rows = [[value]*32]*16+[[0]*32]*16
        for scan,total in ((rows,expected),(zip(*rows),1792)):
            assert sum(len(c.liquid_first(row)) for row in scan)==total
    print('PASS unique count widths, exact 46-byte quota, all class edges and first invalid prefix')


if __name__=='__main__':
    fixtures()
    archive()
    bonus()
