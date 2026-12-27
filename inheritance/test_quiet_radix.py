"""Independent widths, direct polynomial indices and inverse checks."""
from contextlib import redirect_stdout
from io import StringIO
from itertools import product
from pathlib import Path
from random import Random
import quiet_radix as q


def check(b,m,block,a,c):
    for n,bits in [(2**b+1,a),({3:5,12:971}[b],c)]:
        assert bits%(m//block)==0
        w = bits//(m//block)
        size = 1
        for _ in range(block):
            size *= n
        assert 1<<(w-1)<size<=1<<w
        if block==1:
            assert w=={9:4,5:3,4097:13,971:10}[n]


def roundtrip(values,n):
    idx = q.encode(values,n)
    assert idx==sum(v*(n**j) for j,v in enumerate(reversed(values)))
    assert q.decode(idx,n,len(values))==list(values)
    return idx


def test():
    for n in (2,3,5):
        for m in range(6):
            assert [roundtrip(v,n) for v in product(range(n),repeat=m)]==list(range(n**m))
    rng = Random(789)
    for n in (9,5,4097,971):
        for m in (1,8,64):
            for _ in range(64):
                roundtrip([rng.randrange(n) for _ in range(m)],n)
            assert roundtrip([n-1]*m,n)==n**m-1
            for invalid in (-1,n**m):
                try:
                    q.decode(invalid,n,m)
                except ValueError:
                    continue
                raise AssertionError('invalid index')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    test()
    out = StringIO()
    with redirect_stdout(out):
        q.report(check)
    print(out.getvalue(),end='')
    assert out.getvalue() in Path(__file__).with_name('QuietRadix.md').read_text()
