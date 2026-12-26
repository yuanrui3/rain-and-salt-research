"""Exercise complete and partial groups and independently derive byte lengths."""
from random import Random
from indexed import write,lookup
from blocks import FROZEN

rng = Random(193)
checked = 0
for n,widths in [(2218,[45,58,58]),(8082,[52,58,60]),(30723,[60,58,63])]:
    for full in (0,1,15,16,17,31,32,33):
        chunks = []
        lengths = []
        for j in range(full):
            which = j%3
            if which==0:
                block = [rng.randrange(FROZEN,FROZEN+n) for _ in range(32)]
            elif which==1:
                block = [rng.randrange(FROZEN) for _ in range(32)]
            else:
                block = [0,FROZEN]+[rng.randrange(FROZEN+n) for _ in range(30)]
            chunks.extend(block)
            lengths.append(widths[which])
        for tail in (0,1,31):
            values = chunks+[rng.randrange(FROZEN+n) for _ in range(tail)]
            archive = write(values,n)
            assert len(archive)==4+4*((full+15)//16)+sum(lengths)+2*tail
            for j in range(0,full,16):
                start = 4+j//16*4
                assert int.from_bytes(archive[start:start+4],'little')==sum(lengths[:j])
            for k,x in enumerate(values):
                assert lookup(archive,k,n)==x
                checked += 1
            for k in (-1,len(values)):
                try:
                    lookup(archive,k,n)
                except IndexError:
                    continue
                raise AssertionError('Accepted invalid index')
    worst = write([0,FROZEN]*256,n)
    assert len(worst)==8+16*max(widths)
print('PASS',checked,'individual reads across 72 archives and 144 invalid indices')

# All-mixed blocks realize the worst length. Check every tail size through
# the first group rollover as well as a few larger archive boundaries.
archives = 0
for n,w,first in [(2218,58,1),(8082,60,2),(30723,63,5)]:
    for count in list(range(18*32))+[32*32-1,32*32,32*33,32*48,32*49]:
        values = ([0,FROZEN]*((count+1)//2))[:count]
        actual = write(values,n)
        blocks = count//32
        saved = 4+2*count-len(actual)
        assert saved==(64-w)*blocks-4*((blocks+15)//16)
        assert (saved>0)==(blocks>=first)
        if count:
            assert lookup(actual,count-1,n)==values[-1]
        archives += 1
print('PASS',archives,'worst-length archives including every small tail and directory rollovers')
