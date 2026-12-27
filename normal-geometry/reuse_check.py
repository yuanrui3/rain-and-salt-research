"""Independent arithmetic counts and indexed material queries."""
from tile_reuse import SIZE,TILE,MODES,encode,decode,query,sources


def audit(label,raw):
    value = int.from_bytes(raw,'big')
    radix = 2**TILE
    blocks = []
    for _ in range(328):
        value,t = divmod(value,radix)
        blocks.append(t)
    blocks.reverse()
    pairs = list(zip(blocks[::2],blocks[1::2]))
    n,m = len(set(blocks)),len(set(blocks[::2]))
    same = headers = sites = 0
    for a,b in pairs:
        same += a==b
        for j in range(16):
            sites += a%2**68!=b%2**68
            a //= 2**68
            b //= 2**68
        headers += a!=b
    def width(k):
        return next(i for i in range(10) if 2**i>=k)
    base = 164*1100
    common = 12*headers+68*sites
    flagged = common+164+17*(164-same)
    joint = 8+164*width(m)+1100*m+flagged
    counts = [9+328*width(n)+1100*n,base+flagged,base+164*17+common,joint,joint+2952]
    print(label,n,m,same,headers,sites)
    for mode,k in zip(MODES,counts,strict=True):
        data,bits = encode(raw,mode)
        assert k==bits and len(data)==(k+7)//8
        assert decode(data,mode)==raw
        if mode=='indexed':
            for i in reversed(range(164)):
                assert query(data,i)==pairs[i]
        print(mode,k,len(data),SIZE-len(data))


def main():
    print('field unique early identical changed_headers changed_sites')
    print('mode bits bytes saved_bytes')
    audit('constant',bytes(SIZE))
    audit('distinct',sum(i<<(1100*i) for i in range(328)).to_bytes(SIZE,'big'))
    audit('header',b'\x80'+bytes(SIZE-1))
    audit('site',bytes(SIZE-1)+b'\x01')
    for label,data in sources():
        audit(label,data)


if __name__=='__main__':
    main()
