"""Recompute conservative decimal ceilings from the archived rational errors."""
from fractions import Fraction as F
from pathlib import Path
from struct import pack,unpack

HERE = Path(__file__).resolve().parent


def ceiling(x):
    n = -(-x*100*10**9//1)
    return f'{n//10**9}.{n%10**9:09d}%'


def main():
    note = (HERE/'Decode.md').read_text()
    rows = (HERE/'lattice.txt').read_text().splitlines()[1:]
    assert len(rows)==3
    margins = []
    for i,row in enumerate(rows,1):
        sample,_,_,decision,_,_,error,*_ = row.split()
        assert sample==f'S{i}' and decision=='yes'
        e = F(error)
        upper = e+(1+e)/2**24
        assert 0<=e<upper<F(1,100)
        assert f'| {sample} | {ceiling(e)} | {ceiling(upper)} |' in note
        margins.append((F(1,100)-e)*10**6)
    assert F('0.240')<min(margins)<F('0.241')
    assert 2*11<=24 and -48>=-126 and 2*65504<2**17
    def half(x):
        return F(unpack('<e',pack('<e',float(x)))[0])
    b,g,q = F(1),F(3,4096),F(1)
    assert [half(v) for v in (b,g,q)]==[b,g,q]
    y = F('0.990826')
    exact = b+g*q
    rounded = half(exact)
    assert rounded==1+F(1,1024)
    assert abs(exact-y)/y<F(1,100)<abs(rounded-y)/y
    for value in [exact,rounded]:
        assert f'{float(100*abs(value-y)/y):.6f}%' in note
    print('PASS upward bounds and exact binary16 output counterexample')


if __name__=='__main__':
    main()
