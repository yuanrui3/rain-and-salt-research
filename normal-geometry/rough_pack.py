"""Pack the second reconstruction into a contiguous bitstream, then read it back."""
from math import fsum,sqrt
from pathlib import Path
from rough_pair import fields,decode
import numpy as np


def encode(a,d,b,c,r):
    if r:
        if abs(a-d)>r:
            raise OverflowError('difference')
        k = 2**(c-1)-1
        return round((a+d)/2*(2**b-1)),round((a-d)/r*k)+k
    return round(a*(2**b-1)),round(d*(2**c-1))


def replay(field,b,c,r):
    records = [tuple(cell) for row in field.tolist() for cell in zip(*row)]
    stream = bytearray()
    bits = word = 0
    for row in records:
        for j in (0,2):
            u,v = encode(*row[j:j+2],b,c,r)
            assert 0<=u<2**b and 0<=v<2**c
            word = (word<<(b+c))+(u<<c)+v
            bits += b+c
            while bits>=8:
                bits -= 8
                stream.append(word>>bits)
                word %= 1<<bits
    assert not bits and len(stream)*8==5248*(b+c)
    reader = iter(stream)
    def pair():
        nonlocal word,bits
        while bits<b+c:
            word = 256*word+next(reader)
            bits += 8
        bits -= b+c
        u,v = divmod(word>>bits,2**c)
        word %= 1<<bits
        m = u/(2**b-1)
        if not r:
            return m,v/(2**c-1)
        k = 2**(c-1)-1
        assert v<=2*k
        h = (v-k)*r/(2*k)
        return m+h,m-h
    def drift(x):
        return fsum((x[0],-x[1],-x[2],x[3]))
    diffs,refs,peaks = [],[],[]
    for row in records:
        restored = pair()+pair()
        assert min(restored)>=0 and max(restored)<=1
        peaks.append(max(abs(a-d) for a,d in zip(row,restored)))
        diffs.append((drift(row)-drift(restored))**2)
        refs.append(drift(row)**2)
    assert not bits and next(reader,None) is None
    assert fsum(refs)>0
    return len(stream),max(peaks),sqrt(fsum(diffs)/fsum(refs))


def main():
    records = list(fields())
    table = Path(__file__).with_name('rough-pair.txt').read_text().splitlines()
    print('range b c rough_bytes total_bytes worst_peak worst_relative')
    for line in table:
        if not line.startswith('summary '):
            continue
        _,scale,*rest = line.split()
        for key in rest[5:]:
            b,c = map(int,key.split('/'))
            row, = [x.split() for x in table if x.startswith(f'{scale} {b} {c} ')]
            values = [replay(y,b,c,float(scale)) for _,_,_,y in records]
            size,peak,relative = map(max,zip(*values))
            assert peak<=1/1024 and relative<=.1
            np.testing.assert_allclose([peak,relative],list(map(float,row[4:6])),atol=1e-12,rtol=0)
            print(scale,b,c,size,size+30668,f'{peak:.12f}',f'{relative:.12f}')
    for operation in (lambda:encode(1,0,10,12,.125),
                      lambda:decode(np.array([[[1.],[0.],[1.],[0.]]]),10,12,.125)):
        try:
            operation()
        except OverflowError:
            continue
        raise AssertionError('overflow accepted')


if __name__=='__main__':
    main()
