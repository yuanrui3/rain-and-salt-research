"""Keep a common width when bounding the two denominator factors."""
from fractions import Fraction as F
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from roll_sector import c,box,bracket,central,root


def factors(k,v,h,upper):
    u=F(k,c.N)
    a=c.S-(1-u)*h
    linear=-((-a)//1) if upper else a//1
    assert linear>0
    slope,rem=divmod(c.denominator(k,v,h,upper),linear**2)
    assert rem==0 and slope>0
    return linear,slope


def ratio(a,b,k,upper):
    x,y=factors(k,*a,not upper)
    j,l=factors(k,*b,upper)
    return F(j,x)**2,F(l,y)


def correlated(span,k,upper):
    av,ah,_=c.projection(c.A,box(None))
    bv,bh,_=c.projection(c.B,box(span))
    assert av[0]>bv[1]>0
    a=av[not upper],ah[upper]
    b=bv[upper],bh[not upper]
    pairs=[ratio(a,b,t,upper) for t in (1,k)]
    extreme=max if upper else min
    return extreme(i for i,_ in pairs)*extreme(j for _,j in pairs)


def check():
    assert __debug__
    def span(lo,hi):
        def display(n):
            return f'{n//1000000}.{n%1000000:06d}'
        return display(lo*10**6//1)+'–'+display(-((-hi*10**6)//1))
    table=[]
    ratios=[]
    keys=[]
    for line in (root/'cross-view'/'bounds.txt').read_text().splitlines()[1:]:
        key,w,count,l,r,*angles=line.split()
        if w=='700':
            assert count=='294' and tuple(map(int,angles))==c.A+c.B and F(l)==F(r)
            keys.append(key)
            ratios.append((1+F(l))/(1-F(l)))
    assert keys==['S1','S2','S3']
    assert max(19*r/21 for r in ratios)<F('1.047257')
    assert min(21*r/19 for r in ratios)>F('1.062438')
    assert all((r-F('1.047257'))/(r+F('1.047257'))<F('.04986') for r in ratios)
    for d in (F(1,4),F(1,2),F(1),F(2)):
        row=[f'{float(d):g}°']
        for k in (1,2):
            al,ah=bracket(c.A,None,k)
            bl,bh=bracket(c.B,d,k)
            lo,hi=[correlated(d,k,t) for t in (False,True)]
            assert F(bl,ah)<=lo<=hi<=F(bh,al)
            row.append(span(F(bl,ah),F(bh,al)))
            fits=[21*bl>19*r*ah and 19*bh<21*r*al for r in ratios]
            assert fits==[not (k==2 and d==2),True,True]
            if k==1:
                assert lo==F(bl,ah) and hi==F(bh,al)
            else:
                assert lo<central(c.B,225,1.5)/central(c.A,180,1.5)<hi
                labels=''.join('Y' if 21*lo>19*r and 19*hi<21*r else '?' for r in ratios)
                assert labels=='YYY'
                row.append(span(lo,hi))
        table.append('| '+' | '.join(row)+' |')
    text=Path(__file__).with_name('Sector.md').read_text()
    assert table==[line for line in text.splitlines() if line.startswith('| ') and '° |' in line and line[2].isdigit()]
    print('PASS all sector bounds and all three thresholds, initial unresolved case retained')


if __name__=='__main__':
    check()
