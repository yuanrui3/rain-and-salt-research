"""Check the rounded transfer on the RMS scale using two arithmetic routes."""
from decimal import Decimal, localcontext
from fractions import Fraction as F
from itertools import permutations
import shared_mass as s

TOL = F(1,10**9)


def label(a,b):
    residual = abs(b-a)-TOL**2
    if residual<=0 or residual**2<=4*min(a,b)*TOL**2:
        return 'T'
    return 'H' if b>a else 'L'


def measure(a,b):
    with localcontext() as ctx:
        ctx.prec = 60
        root = lambda x: (Decimal(x.numerator)/Decimal(x.denominator)).sqrt()
        change = root(b)-root(a)
        letter = 'T' if abs(change)<=Decimal('1e-9') else 'H' if change>0 else 'L'
        assert letter==label(a,b)
        return letter,format(float(change),'+.8e')


def report():
    labels,scores,images = s.m.influence.predictions()
    data = s.m.influence.collect(scores,images)
    unit = F(1,len(labels))
    fields = [[tuple(F(float(x)) for x in data[arm,name]) for arm in ('main','both')]
              for name in s.m.folds.CHANNELS]
    signed = [[sign*(y-x) for x,y in zip(a,b,strict=True)]
              for sign,(a,b) in zip(s.SIGNS,fields,strict=True)]
    start = [sum(v)*unit for v in signed]
    choices = []
    for block in s.m.groups(labels):
        for i,j in permutations(block,2):
            row = s.interval(start,[v[i]-v[j] for v in signed],unit)
            if row is not None:
                choices.append((row[0],-row[1],i,j))
    low,neg,i,j = min(choices)
    moves = (F(0),low,(low-neg)/2,F(483,100000))
    assert all(0<=x<=unit for x in moves) and labels[i]==labels[j]
    for name,pair in zip(s.m.folds.CHANNELS,fields,strict=True):
        values = []
        for x in moves:
            moments = [sum(field)*unit+x*(field[j]-field[i]) for field in pair]
            values.extend(measure(*moments))
        print(name,*values)


if __name__=='__main__':
    report()
