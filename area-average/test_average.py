"""Stress the averaging calculation on invented fields only."""
from fractions import Fraction as F
import numpy as np

from average import difference, scaled, value
from quadrants import integer, score


def run():
    rng = np.random.default_rng(837)
    count = 0
    for size in (1,3):
        names = ('neural','table','omitted','target')
        fields = [rng.integers(-9,10,(2,17,13,size))*2.**(-i-1) for i in range(4)]
        # A branch-constant field and two entirely different branches.
        fields[2][1] = fields[2][0]
        scale, (p,q,_,r) = scaled(*fields)
        data = dict(zip(names,map(integer,fields)))
        for n in range(5):
            direct = score(data,n)
            for j,matched in enumerate((True,False)):
                c = difference(p,q,r,scale,matched)
                expected = value(c,F(n,4))
                assert expected==direct['neural'][j]-direct['table'][j]
                if not matched:
                    assert expected==direct['neural'][2]-direct['table'][2]
                count += 1
        # Vanishing target and zero prediction leave the variance term zero.
        zeros = {k:0*v for k,v in data.items()}
        assert all(all(x==0 for x in result) for result in score(zeros,4).values())
        assert not difference(p,p,r,scale,True)
    print(f'PASS {count} synthetic width scores, common nulls and variance controls')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
