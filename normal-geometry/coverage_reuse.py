"""Sparse coverage corrections over the fixed 13-bit predicted replay."""
from own_cost import collect,encode,decode
from tile_reuse import take

BASE = 4172
N = 164
FIXED = BASE+15*N
OFFSETS = 2*((N-1)//8)


def compress(raw,width):
    if len(raw)!=BASE+21*N or width not in (6,8):
        raise ValueError('layout')
    fixed = bytearray(raw[:BASE])
    offsets,values = bytearray(),bytearray()
    word = 0
    for i in range(N):
        if i and i%8==0:
            offsets.extend(len(values).to_bytes(2,'little'))
        p = BASE+i*21
        fixed.extend(raw[p:p+2]+raw[p+8:p+21])
        mask = 0
        for k in range(6):
            if raw[p+k+2]!=raw[p+k%2]:
                mask |= 1<<k
                values.append(raw[p+k+2])
        word = (word<<width)|mask
    assert len(offsets)==OFFSETS and len(fixed)==FIXED and N*width%8==0
    return bytes(fixed)+word.to_bytes(N*width//8,'big')+offsets+values


def offset(raw,start,block):
    if block==0:
        return 0
    return int.from_bytes(raw[start+2*block-2:start+2*block],'little')


def lookup(raw,width,i):
    if not 0<=i<N:
        raise IndexError(i)
    start = FIXED+N*width//8
    pos = start+OFFSETS+offset(raw,start,i//8)
    for j in range(i-i%8,i):
        pos += take(raw,FIXED*8+j*width,width).bit_count()
    mask = take(raw,FIXED*8+i*width,width)
    p = BASE+15*i
    row = bytearray(raw[p:p+2]*4)
    for k in range(6):
        if mask&(1<<k):
            row[2+k] = raw[pos]
            pos += 1
    return bytes(row)+raw[p+2:p+15]


def expand(raw,width):
    if width not in (6,8) or len(raw)<FIXED+N*width//8+OFFSETS:
        raise ValueError('layout')
    start = FIXED+N*width//8
    masks = ''.join(format(x,'08b') for x in raw[FIXED:start])
    values = raw[start+OFFSETS:]
    pos = 0
    out = bytearray(raw[:BASE])
    for i in range(N):
        if i and i%8==0:
            q = start+2*(i//8-1)
            if raw[q]+256*raw[q+1]!=pos:
                raise ValueError('offset')
        mask = int(masks[width*i:width*(i+1)],2)
        if mask>63:
            raise ValueError('mask')
        p = BASE+15*i
        out.extend(raw[p:p+2])
        for k in range(6):
            x = raw[p+k%2]
            if (mask>>k)&1:
                if pos>=len(values) or values[pos]==x:
                    raise ValueError('exception')
                x = values[pos]
                pos += 1
            out.append(x)
        out.extend(raw[p+2:p+15])
    if pos!=len(values):
        raise ValueError('tail')
    return bytes(out)


def check(raw,width):
    blob = compress(raw,width)
    assert expand(blob,width)==raw
    for i in reversed(range(N)):
        p = BASE+i*21
        assert lookup(blob,width,i)==raw[p:p+21]
    return blob


def main():
    rows = collect()
    raw = encode([rows['own',k][0] for k in ('main','both')],13,4)
    diff = [sum(raw[p+j]!=raw[p+j%2] for j in range(2,8)) for p in range(BASE,len(raw),21)]
    print('exceptions',sum(diff),'affected',N-diff.count(0),'histogram',*[diff.count(i) for i in range(7)])
    for width in (8,6):
        blob = check(raw,width)
        assert len(blob)==FIXED+N*width//8+OFFSETS+sum(diff)
        for a,b in zip(decode(raw,13,4)[0],decode(expand(blob,width),13,4)[0],strict=True):
            assert a.tobytes()==b.tobytes()
        print('mask',width,'bytes',len(blob),'saved',len(raw)-len(blob),'extra',len(blob)-FIXED,
              'max_prior_masks',max(i%8 for i in range(N)))


if __name__=='__main__':
    main()
