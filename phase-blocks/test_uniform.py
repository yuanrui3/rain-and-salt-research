from blocks import FROZEN
from indexed import write as indexed
from uniform import write,lookup
from random import Random
from struct import unpack_from
from pathlib import Path

rng = Random(125)
checked = 0
for n,size,liquid,frozen in [(2218,58,45,58),(8082,60,52,58),(30723,63,60,58)]:
    base = n+FROZEN
    assert 256**(size-1)<base**32<=256**size
    a = [0,FROZEN]*16
    b = [FROZEN]*32
    c = [0]*32
    for j in range(17):
        for k in range(17-j):
            blocks = [a]*(16-j-k)+[b]*j+[c]*k
            rng.shuffle(blocks)
            tail = [rng.randrange(base) for _ in range((j+k)%4)]
            values = sum(blocks,[])+tail
            fixed = write(values,n)
            other = indexed(values,n)
            assert len(fixed)==4+16*size+2*len(tail)
            assert len(fixed)-len(other)==j*(size-liquid)+k*(size-frozen)-4
            for t in (0,1,31,32,511,len(values)-1):
                assert lookup(fixed,t,n)==values[t]
            checked += 1
    note = Path(__file__).with_name('README.md').read_text()
    assert f'| {n:,} | 1,028 | {4+16*size:,} | {8+16*liquid:,} | {8+16*frozen:,} | {8+16*size:,} |' in note
print('PASS',checked,'phase compositions with identical counts, tails and fixed-block control')

# Test a replacement directory separately from the payload reader.
for n,w,saving in [(2218,58,208),(8082,60,128),(30723,63,80)]:
    options = [[0]*32,[FROZEN]*32,[0,FROZEN]*16]
    assert max(16*(w+8-len(indexed(block,n))) for block in options)==saving
    for count in (1,2,15,16,17,31,32,33,81):
        # First three full groups attain every pure class. Last may be partial.
        blocks = [options[j//16] if j<48 else rng.choice(options)
                  for j in range(16*(count-1)+rng.randrange(1,17))]
        data = indexed([x for block in blocks for x in block],n)
        starts = unpack_from('<'+'I'*count,data,4)
        if count==81:
            assert starts[-1]>65535
        directory = bytearray()
        for j,start in enumerate(starts):
            if j%16==0:
                directory.extend(start.to_bytes(4,'little'))
            else:
                directory.append(16*w-(start-starts[j-1]))
        assert len(directory)==count+3*((count+15)//16)
        for j in range(count):
            q,r = divmod(j,16)
            at = q*19
            origin = int.from_bytes(directory[at:at+4],'little')
            recovered = origin+r*16*w-sum(directory[at+4:at+4+r])
            assert recovered==starts[j]
print('PASS grouped savings bounds and addressing through 81 groups')
