"""Exact coverage and frost exceptions with bounded indexed reads."""
from coverage_reuse import BASE,N,OFFSETS,FIXED,compress,collect,encode,take,offset

C = BASE+2*N
CO = C+6*N//8
F = CO+OFFSETS


def layout(a):
    if a not in (2,4):
        raise ValueError('anchors')
    mask = F+13*a*N//8
    index = mask+(8-a)*N//8
    return mask,index,index+OFFSETS


def bits(xs,width):
    s = ''.join(format(x,f'0{width}b') for x in xs)
    return int(s+'0'*(-len(s)%8) or '0',2).to_bytes((len(s)+7)//8,'big')


def pack(raw,a):
    _,_,end = layout(a)
    cov = compress(raw,6)
    fixed = bytearray(raw[:BASE])
    masks,anchors,delta = [],[],[]
    index = bytearray()
    for i in range(N):
        if i and i%8==0:
            index.extend(len(delta).to_bytes(2,'little'))
        p = BASE+21*i
        fixed.extend(raw[p:p+2])
        codes = [take(raw,8*(p+8)+13*k,13) for k in range(8)]
        m = 0
        for k,x in enumerate(codes):
            if k%4<2 and (a==4 or k<2):
                anchors.append(x)
            elif x!=codes[(k//4*4 if a==4 else 0)+k%2]:
                m |= 1<<(k-2 if a==2 else k//4*2+k%2)
                delta.append(x)
        masks.append(m)
    fixed.extend(cov[FIXED:FIXED+F-C])
    fixed.extend(bits(anchors,13)+bits(masks,8-a)+index)
    assert len(fixed)==end
    # The two variable streams are addressed from opposite ends.
    return bytes(fixed)+cov[FIXED+F-C:]+bits(delta,13)[::-1]


def lookup(blob,a,i):
    if not 0<=i<N:
        raise IndexError(i)
    m,o,end = layout(a)
    def locate(start,index,width):
        pos = offset(blob,index,i//8)
        for j in range(i-i%8,i+1):
            mask = take(blob,start*8+j*width,width)
            if j!=i:
                pos += mask.bit_count()
        return pos,mask
    c,cm = locate(C,CO,6)
    f,fm = locate(m,o,8-a)
    row = bytearray(blob[BASE+2*i:BASE+2*i+2]*4)
    for k in range(6):
        if cm&(1<<k):
            row[k+2] = blob[end+c]
            c += 1
    anchors = [take(blob,F*8+13*(i*a+k),13) for k in range(a)]
    x = anchors*4 if a==2 else anchors[:2]*2+anchors[2:]*2
    columns = range(2,8) if a==2 else (2,3,6,7)
    tail = memoryview(blob)[::-1]
    for j,k in enumerate(columns):
        if fm&(1<<j):
            x[k] = take(tail,f*13,13)
            f += 1
    return bytes(row)+bits(x,13)


def unpack(blob,a):
    m,o,end = layout(a)
    if len(blob)<end:
        raise ValueError('short')
    def read(data,w):
        s = ''.join(f'{b:08b}' for b in data)
        return [int(s[i:i+w],2) for i in range(0,len(s)-w+1,w)]
    cm = read(blob[C:CO],6)
    fm = read(blob[m:o],8-a)
    nc,nf = [sum(v.bit_count() for v in masks) for masks in (cm,fm)]
    if len(blob)!=end+nc+(13*nf+7)//8:
        raise ValueError('length')
    tail = blob[end+nc:][::-1]
    if tail and tail[-1]&((1<<(-13*nf%8))-1):
        raise ValueError('padding')
    exceptions = iter(read(tail,13))
    anchors = iter(read(blob[F:m],13))
    c = f = 0
    out = bytearray(blob[:BASE])
    for i in range(N):
        if i and i%8==0:
            for start,count in ((CO,c),(o,f)):
                p = start+2*(i//8-1)
                if blob[p:p+2]!=count.to_bytes(2,'little'):
                    raise ValueError('offset')
        for k in range(8):
            v = blob[BASE+i*2+k%2]
            if k>=2 and cm[i]>>(k-2)&1:
                if v==blob[end+c]:
                    raise ValueError('redundant coverage')
                v = blob[end+c]
                c += 1
            out.append(v)
        word = 0
        ref = []
        mask = fm[i]
        for k in range(8):
            if k<2 or (a==4 and k in (4,5)):
                val = next(anchors)
                ref.append(val)
            else:
                val = ref[-2+k%2]
                if mask&1:
                    x = next(exceptions)
                    if x==val:
                        raise ValueError('redundant frost')
                    val = x
                    f += 1
                mask >>= 1
            word = word*8192+val
        out.extend(word.to_bytes(13,'big'))
    assert (c,f)==(nc,nf)
    return bytes(out)


def check(raw,a):
    blob = pack(raw,a)
    assert unpack(blob,a)==raw
    for i in reversed(range(N)):
        p = BASE+21*i
        assert lookup(blob,a,i)==raw[p:p+21]
    return blob


def main():
    rows = collect()
    raw = encode([rows['own',k][0] for k in ('main','both')],13,4)
    base = len(compress(raw,6))
    assert base==6866
    print('anchors params cov_anchor cov_mask cov_index cov_exc frost_anchor frost_mask frost_index frost_exc count bytes saved masks_including_current')
    for a in (2,4):
        b = check(raw,a)
        m,o,end = layout(a)
        n = sum(x.bit_count() for x in b[m:o])
        nc = sum(x.bit_count() for x in b[C:CO])
        parts = [BASE,C-BASE,CO-C,F-CO,nc,m-F,o-m,end-o,(13*n+7)//8]
        assert sum(parts)==len(b)
        print(a,*parts,n,len(b),base-len(b),max(2*(1+i%8) for i in range(N)))


if __name__=='__main__':
    main()
