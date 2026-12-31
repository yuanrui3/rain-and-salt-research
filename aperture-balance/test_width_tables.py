"""Check the rounded claims against the arithmetic shown by the three runners."""
from pathlib import Path
from contextlib import redirect_stdout
from io import StringIO
from fractions import Fraction as F
import sys
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
import width_slope
import width_cut
import width_share


def lines(module):
    text=StringIO()
    with redirect_stdout(text):
        module.check()
    return text.getvalue().splitlines()


def fmt(n,places):
    a,b=divmod(n,10**places)
    return f'{a}.{b:0{places}d}'


def table(text):
    return [x for x in text.splitlines() if x.startswith(('| 0','| 1','| S1 ','| S2 ','| S3 '))]


def check(slope,share):
    log=lines(width_slope)
    assert len(log)==5
    rows=[]
    for pos,name in ((1,'1/2048 to 2/2048'),(3,'0 to 1')):
        coef=log[pos].split('/1e6 ')[1].strip('[]').split(', ')
        assert len(coef)==3 and min(map(int,coef))>0
        rows.append('| '+name+' | '+' | '.join(fmt(int(n),6) for n in coef)+' |')
        l,r=map(int,log[pos+1].split('/1e9 ')[1].split())
        assert f'[{fmt(l,9)}, {fmt(r,9)}]' in slope
    for line in lines(width_cut):
        key,_,_,left,right,_,a,b=line.split()
        assert F(int(a),10**6)<=F(int(left),2**20)<F(int(right),2**20)<=F(int(b),10**6)
        rows.append(f'| {key} | {fmt(int(a),6)} | {fmt(int(b),6)} | {left}, {right} |')
    assert len(rows)==5 and rows==table(slope)
    assert 'U = '+fmt(r,9)+',' in share
    rows=[]
    for cut,top,values in width_share.rows():
        assert top*10**9==int(top*10**9)
        parts=[str(cut),fmt(int(top*10**9),9)]
        for b,a in values:
            parts.append(' / '.join(fmt(x*10000//1,2) for x in (b,a)))
        rows.append('| '+' | '.join(parts)+' |')
    assert len(rows)==4 and rows==table(share)


if __name__=='__main__':
    assert __debug__
    check(*(here.joinpath(name+'.md').read_text(encoding='utf8') for name in ('Slope','Share')))
    print('PASS slope, ratio, threshold and contribution tables')
