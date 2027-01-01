"""Independent station checks for the printed paths and runoff comparisons."""
from fractions import Fraction as F
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from test_intake_cone import integrate

HERE=Path(__file__).resolve().parent


def table(name):
    text=(HERE/name).read_text()
    return [[s.strip() for s in row.replace('−','-').split('|')[1:-1]]
            for row in text.splitlines() if row.startswith('| ') and row[2] in '−08']


def path(b):
    raw=[0,max(-b,0),max(b,0),16]
    # Normalize by summing trapezoids directly.
    area=sum(F(a+c,2) for a,c in zip(raw,raw[1:]))
    k=[F(16)*q/area for q in raw]
    p=[(a+c)/2 for a,c in zip(k,k[1:])]
    assert sum(p)==16
    return k,p


def check():
    rain=table('KnotWindow.md')
    excess=table('KnotIntake.md')
    assert len(rain)==len(excess)==4
    assert [F(row[0]) for row in rain]==[F(-8,7),F(-8,15),0,F(8,7)]
    for (b,k,p,y),(s,ends,mean,instant) in zip(rain,excess):
        rates,depth=path(F(b))
        assert all((1000*q).denominator==1 for q in rates)
        assert [F(x) for x in k.split(',')]==rates
        assert [F(x) for x in p.split(',')]==depth
        assert b==s and rates[-2:]==[F(x) for x in ends.split(' to ')]
        assert F(y)==F(mean)==sum(max(0,q-10) for q in depth)
        assert F(instant)==sum(integrate(a,c,F(1)) for a,c in zip(rates,rates[1:]))
        assert F(instant)>5
    for sign in (-1,1):
        for x in map(F,('0','1','1.77','1.78','2')):
            k,_=path(sign*x)
            a,c=k[-2:]
            gap=integrate(a,c,F(1))-5
            if sign<0:
                assert gap*512*(8+x)==10496-6080*x+100*x*x
            else:
                assert gap*2*(256-16*x)*(8+x)==10496-4800*x+260*x*x
                assert gap>=F(121,280)
                for n in (1,2,3,4,5,8):
                    hourly=[a+(c-a)*F(i,n) for i in range(n+1)]
                    loss=sum(max(F(0),(u+v)/2-10)/n for u,v in zip(hourly,hourly[1:]))
                    assert 0<=gap+5-loss<=(c-a)/(8*n*n)
                    if n>=3:
                        assert loss>5
                    if n==2 and x==2:
                        assert loss==5
    assert integrate(0,F(128,5),F(1))==F(1521,320)
    print('PASS station table, runoff table, signed margins and subdivision bounds')


if __name__=='__main__':
    assert __debug__
    check()
