"""Mixed width byte streams. Independent per-field packing and scalar decoding."""
from math import asin,degrees,dist,fsum,hypot,sqrt
from pathlib import Path
import numpy as np
from pair_pack import encode,decode
from pair_storage import restore
from score import observations


def transfer(name,pairs,b,c,scale):
    sizes = [b,b,c,c]
    scales = [scale]*2+([1,1] if name.endswith('delta') else [scale,scale])
    stream = bytearray()
    bits = word = 0
    for i,t in enumerate(encode(name,pairs)):
        width = sizes[i%4]
        n = 2**(width-1)-1
        assert abs(t)<=scales[i%4]
        # Offset binary, all ones reserved.
        word = (word<<width) | (round(t/scales[i%4]*n)+n)
        bits += width
        while bits>=8:
            bits -= 8
            stream.append(word>>bits)
            word %= 1<<bits
    assert bits==0 and 8*len(stream)==len(pairs)*sum(sizes)
    def read():
        bits = word = i = 0
        for byte in stream:
            word = word*256+byte
            bits += 8
            while bits>=sizes[i%4]:
                width = sizes[i%4]
                bits -= width
                n = 2**(width-1)-1
                t = (word>>bits)-n
                assert -n<=t<=n
                yield t*scales[i%4]/n
                word %= 1<<bits
                i += 1
        assert bits==0 and i==4*len(pairs)
    return len(stream),list(decode(name,read()))


def check(field,name,b,c,scale):
    cells = field.transpose(0,2,1,3).reshape(-1,4,3).tolist()
    pairs = [(row[i],row[i+1]) for row in cells for i in (0,2)]
    size,decoded = transfer(name,pairs,b,c,scale)
    known = restore(field,name,b,c,scale).transpose(0,2,1,3).reshape(-1,2,3)
    np.testing.assert_allclose(decoded,known,atol=1e-12,rtol=0)
    errors = [dist(p,q) for a,d in zip(pairs,decoded,strict=True) for p,q in zip(a,d)]
    def drift(items):
        return [(u-v)-(w-z) for u,v,w,z in zip(*items[0],*items[1])]
    raw,err = [],[]
    for i in range(0,len(pairs),2):
        x = drift(pairs[i:i+2])
        raw.append(hypot(*x)**2)
        err.append(dist(x,drift(decoded[i:i+2]))**2)
    return size,2*degrees(asin(max(errors)/2)),sqrt(fsum(e*e for e in errors)/len(errors)),sqrt(fsum(err)/fsum(raw))


def main():
    fields = [b for _,_,_,b in observations()]
    table = Path(__file__).with_name('range-pair.txt').read_text().splitlines()
    print('scale method tolerance b c bits bytes angle rms relative')
    for line in table:
        if not line.startswith('summary '):
            continue
        _,s,name,tol,count,bits,*widths = line.split()
        for width in widths:
            b,c = map(int,width.split('/'))
            values = [check(x,name,b,c,float(s)) for x in fields]
            size,a,e,r = map(max,zip(*values))
            assert a<=float(tol) and r<=.1 and int(bits)*5248==size*8
            row = next(x for x in table if x.startswith(f'{s} {name} {b} {c} '))
            np.testing.assert_allclose([a,e,r],list(map(float,row.split()[5:])),rtol=0,atol=1e-10)
            print(s,name,tol,b,c,bits,size,f'{a:.9f}',f'{e:.10f}',f'{r:.9f}')


if __name__=='__main__':
    main()
