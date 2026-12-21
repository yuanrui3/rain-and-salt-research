from fractions import Fraction as F
from payload import rounded
from pathlib import Path


def main():
    text = Path(__file__).with_name('Checks.md').read_text()
    for x,y in [('1.02','1.01953125'),('0.98','0.97998046875')]:
        assert x in text and y in text
        assert rounded([F(x)])[1]==[F(y)]
        assert (abs(1-F(y))<=F(1,50))==(F(x)>1)
    u = F(1,2048)
    for pct in (1,2,5):
        t = F(pct,100)
        for sign in (-1,1):
            actual = (1+sign*t*F(9,10))*(1+sign*u)**2
            assert abs(actual-1)<t
    assert F('0.17155')**2-6*F('0.17155')+1>0
    assert F('0.17165')**2-6*F('0.17165')+1<0
    assert '17.16%' in text
    print('PASS threshold, binary16 boundary examples and normal-range margins')


if __name__=='__main__':
    main()
