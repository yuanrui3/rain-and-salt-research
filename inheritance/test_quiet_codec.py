"""Byte order, malformed fields, every transition, packed replay and size controls."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from struct import unpack
import quiet_codec as q


def invalid(f,*args):
    try:
        list(f(*args))
    except ValueError:
        return
    raise AssertionError('invalid field accepted')


def test(b):
    labels,n,table = q.quotient(b)
    s = 1<<b
    bits = (n-1).bit_length()
    w = (bits+7)//8
    threshold,*edges = unpack('<H'+('B' if w==1 else 'H')*(2*n),table)
    assert set(labels)==set(range(n))
    assert all((x>=s//2)==(c>=threshold) for x,c in enumerate(labels))
    for i,c in enumerate(labels):
        for g in (0,1):
            assert edges[2*c+g]==labels[round((3*i+s*g)/4)]
    for count in [*range(18),s+1]:
        states = [j*5%(s+1) for j in range(count)]
        packed = q.pack((labels[x] for x in states),n)
        for g in [1,0,0,1,1,1,0,0]:
            expected = [labels[x] for x in states]
            number = sum(c<<(bits*i) for i,c in enumerate(expected))
            assert packed==number.to_bytes((bits*count+7)//8,'little')
            assert list(q.unpack(packed,count,n))==expected
            states = [round((3*x+s*g)/4) for x in states]
            packed = q.update(packed,count,n,table,g)
            assert list(q.unpack(packed,count,n))==[labels[x] for x in states]
    for value in range(n,1<<bits):
        invalid(q.unpack,value.to_bytes(w,'little'),1,n)
    for value in (-1,n):
        invalid(q.pack,[value],n)
    for bad in (b'',bytes(w+1),(1<<bits).to_bytes(w,'little')):
        invalid(q.update,bad,1,n,table,0)
    invalid(q.update,b'',0,n,table[:-1],1)
    invalid(q.update,b'',0,n,table,2)
    for overhead in [2+2*n*w,2+(2*n+s+1)*w]:
        first = q.first(b,bits,overhead)
        for count in [*range(first+1),4096,65536]:
            raw = -(-(b+1)*count//8)
            small = overhead+(-(-bits*count//8))
            assert q.sizes(b,count,bits,overhead)==(raw,small)
            if count<=first:
                assert (raw>small)==(count==first)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    for bits in (3,12):
        test(bits)
    result = StringIO()
    with redirect_stdout(result):
        q.report()
    print(result.getvalue(),end='')
    assert result.getvalue() in Path(__file__).with_name('QuietCodec.md').read_text()
