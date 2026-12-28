"""Exact monotone scalar readouts on the inspected keys."""
from fractions import Fraction as F
from drift_order_pairs import HERE, get_fields
from hashlib import sha256

PLAN = '837c791ff181bc5ddd266fa499bf4b5239208fe794db4d4e4ba56f0ea778431e'


def score(arms, f):
    # All gates have power-of-two denominators. Use one common scale.
    keys = {k for arm in arms for row in arm for k in row}
    den = max(g.as_integer_ratio()[1] for g,x in keys)
    values = {x:f(x) for g,x in keys}
    from math import lcm
    scale = 4*den*lcm(*(v.denominator for v in values.values()))
    lookup = {}
    for g,x in keys:
        v = scale*(F(1,4)+F(g)*values[x]/2)
        assert v.denominator == 1
        lookup[g,x] = int(v)
    def total(rows):
        return sum((lookup[c]-lookup[d]-lookup[a]+lookup[b])**2
                   for a,b,c,d in rows)
    return F(total(arms[1])-total(arms[0]),scale**2)


def sign(x):
    return int(x>0)-int(x<0)


def main():
    assert __debug__ and sha256((HERE/'DriftOrderStepsPlan.md').read_bytes()).hexdigest()==PLAN
    arms = get_fields(True)[2]
    ramp = lambda x:F(x,255)
    print('zero',sign(score(arms,lambda x:F(0))),'linear',sign(score(arms,ramp)))
    signs = [sign(score(arms,lambda x:F(int(x>=t)))) for t in range(1,256)]
    for s in (-1,0,1):
        first = signs.index(s)+1 if s in signs else None
        print('sign',s,'count',signs.count(s),'first',first)
        if s and first and -s in signs:
            for i in range(1,65):
                w = F(1,2**i)
                if sign(score(arms,lambda x:w*ramp(x)+(1-w)*int(x>=first)))==s:
                    print('mix',s,i)
                    break
            else:
                print('mix',s,'failed')


if __name__=='__main__':
    main()
