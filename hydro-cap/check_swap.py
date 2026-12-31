"""Signed pulse contrasts and response-law identities. No physical rollout."""
from collections import Counter
from fractions import Fraction as F
from math import factorial
from pathlib import Path


def swap(x):
    return x[0],x[2],x[1],x[3]


def through(x,t):
    # Number of complete half-pulses through a whole-hour endpoint.
    return sum(bit*min(2,max(0,t-hour+1)) for hour,bit in zip((1,3,4,6),x))


def check():
    assert __debug__
    rows=[line.split('|') for line in Path(__file__).with_name('Window.md').read_text().splitlines()
          if line.startswith(('| 1 |','| 3 |'))]
    def law(j):
        return Counter({tuple(map(int,row[j].strip())):F(int(row[1]),7) for row in rows})
    A,B=law(2),law(3)
    success={(0,0,1,0),(0,0,0,1)}
    for truth,other in ((A,B),(B,A)):
        assert Counter({swap(x):w for x,w in truth.items()})==other
        q=sum(truth[x] for x in success)
        assert 7*q in (3,4)
        for wrong,forecast in enumerate((truth,other)):
            for bad in (0,1):
                p=sum(mass for x,mass in forecast.items() if (swap(x) if bad else x) in success)
                regret=max(0,2*q-1)-int(p>F(1,2))*(2*q-1)
                assert 7*regret==49*(p-q)**2==(wrong!=bad)
        for t in range(8):
            errors={x:F(9,2)*(through(swap(x),t)-through(x,t)) for x in truth}
            assert all(v==F(9,2)*(x[2]-x[1])*(t in (3,4)) for x,v in errors.items())
            assert sum(truth[x]*v for x,v in errors.items())==0
            assert sum(truth[x]*abs(v) for x,v in errors.items())==F(18,7)*(t in (3,4))
    x,y=(0,0,1,1),(0,0,0,1)
    assert A[x]==F(1,7) and A[y]==F(3,7)
    assert through(x,3)==through(y,3)==through(swap(y),3)==0 and through(swap(x),3)==1
    a=F(1,48)
    hi=sum((-a)**i/factorial(i) for i in range(9))
    lo=hi-a**9/factorial(9)
    margin=F(9,2)*lo**3*(1-hi**2),F(9,2)*hi**3*(1-lo**2)
    assert F('.172515')<margin[0]<margin[1]<F('.172525')
    assert margin[0]/7>F('.0246')
    text=Path(__file__).with_name('Swap.md').read_text()
    assert all(t in text for t in ('0.17252','0.0246','18/7','1/49'))
    print('PASS pushforwards, signed vs absolute hourly residuals and physical ambiguity')


if __name__=='__main__':
    check()
