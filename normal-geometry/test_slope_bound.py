"""Rational certificate for the 0.01 degree threshold. Audit every scored path."""
from fractions import Fraction as F
from pathlib import Path


def main():
    root = F(1415,1000)
    assert root**2 > 2
    p,v,z = root*F(15,128),root/32,F(98,100)
    assert z*z*(1+p*p)<1
    a = F(101,100)
    assert a*a>1+(p/(1+z))**2
    b = 1/(1+z)+p/(1+z)**2
    assert 1-v*v/4>F(999,1000)**2
    error = (1+v*(a+p*b)/2)*p/1022+v/8190/(2*F(999,1000))
    # 3.14 < pi, and sin(t) >= t-t^3/6 on [0,1].
    t = F(314,100)/36000
    assert error < 2*(t-t**3/6)
    rows = Path(__file__).with_name('slope-guard-checked.txt').read_text().splitlines()[1:]
    assert len(rows)==40
    assert len({tuple(r.split()[:4]) for r in rows})==40
    old = Path(__file__).with_name('motion-transfer-checked.txt').read_text().splitlines()
    for row in rows:
        r = row.split()
        assert len(r)==14 and int(r[6])==0 and float(r[7])<.01 and float(r[8])<.1
        match, = [l.split() for l in old if l.split()[:4]==r[:4] and l.split()[6]=='transport']
        for j in (0,1):
            assert abs(float(r[9+j])-float(match[7+j])-float(r[12+j]))<2e-14
    print('PASS rational fit bound and forty motion records')


if __name__=='__main__':
    main()
