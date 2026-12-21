"""Reconstruct the two search records and check the frozen original scores."""
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent


def percentage(x):
    return '—' if x=='-' else f'{100*float(F(x)):.6f}%'


def table(scores,archive):
    header,*rows = scores.splitlines()
    assert header=='sample original fixed overall tuples steps error reverse_fixed reverse_overall reverse_tuples reverse_steps'
    assert len(rows)==3
    lines = ['| Specimen | Direction | Original error | Fixed | Overall | Tuples | Iterations | Returned error |',
             '|---|---|---:|---|---|---:|---:|---:|']
    for i,row in enumerate(rows,1):
        name,orig,a,b,n,k,e,c,d,m,l = row.split()
        old = archive.splitlines()[i].split()
        assert name==old[1]==f'S{i}' and orig==old[5] and old[0]=='1'
        assert (F(orig)<=F(1,100))==(old[6]=='pass')
        assert (e!='-')==(b in ('yes','original'))
        if e!='-':
            assert 0<=F(e)<=F(1,100)
        if b=='original':
            assert e==orig and a=='unknown'
        for left,right in ((a,c),(b,d)):
            assert left==right or 'unknown' in (left,right) or left=='original'
        if b in ('yes','no') and d in ('yes','no'):
            assert n==m
        for direction,x,y,count,steps,error in [('up',a,b,n,k,e),('down',c,d,m,l,'-')]:
            assert x in ('yes','no','unknown')
            assert y in ('yes','no','unknown') or (direction=='up' and y=='original')
            assert 1<=int(count)<=int(steps)<=100000
            if x=='yes':
                assert y=='yes' and count=='1'
            if F(orig)<=F(1,100):
                assert x!='no' and y!='no'
            if y=='unknown':
                assert steps=='100000'
            lines.append(f'| {name} | {direction} | {percentage(orig)} | {x} | {y} | {count} | {steps} | {percentage(error)} |')
    return '\n'.join(lines)


if __name__=='__main__':
    print(table((HERE/'lattice.txt').read_text(),(HERE/'scores.txt').read_text()))
