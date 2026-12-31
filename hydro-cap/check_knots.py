"""Compare weighted histograms of integrated triangular pulses in exact mm."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path


def area(t):
    # Integral from minus infinity up to t of an 8 mm/h triangle centered at 0.
    if t<=-1:
        return 0
    if t<=0:
        return 4*(t+1)**2
    if t<1:
        return 8-4*(1-t)**2
    return 8


def coefficients(a,b):
    return tuple(area(b-i)-area(a-i) for i in range(1,5))


def check():
    assert __debug__
    # Read the example directly to avoid silently changing the two ensembles.
    rows=[s.split('|') for s in Path(__file__).with_name('Window.md').read_text().splitlines()
          if s.startswith(('| 1 |','| 3 |'))]
    assert len(rows)==5
    def law(col,coeff):
        result=Counter()
        for row in rows:
            bits=tuple(map(int,row[col].strip()))
            assert len(bits)==4 and set(bits)<={0,1}
            result[sum(x*y for x,y in zip(bits,coeff))]+=F(int(row[1]),7)
        assert sum(result.values())==1
        return result
    for i,j in combinations(range(6),2):
        weights=coefficients(i,j)
        assert law(2,weights)==law(3,weights)
    partial=coefficients(F(3,2),4)
    assert partial==(1,7,8,4)
    assert law(2,partial)[7]==F(1,7) and law(3,partial)[7]==0
    C=F(297,5)
    assert 8-4*C/48>3 and 330<360
    # W3-W2 = 4 r (1-r^2) with r in (1-a,1-a+a^2/2), a=1/48.
    a=F(1,48)
    assert 4*(1-a)*(1-(1-a+a*a/2)**2)>F(15,100)
    assert '(1,7,8,4)' in Path(__file__).with_name('Knots.md').read_text()
    print('PASS triangle areas and 15 windows, fractional distinction and stock margins')


if __name__=='__main__':
    check()
