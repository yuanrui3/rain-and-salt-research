"""Small-grid integration checks independent of the material comparison."""
from fractions import Fraction as Q
from itertools import permutations
from random import Random
from unittest.mock import patch

from risk import NODES
from quadrature import assigned, comparison, direct, rectangles, tent
from test_risk import grid


def test():
    rng = Random(883)
    for n in (1,2):
        for fair in (True,False):
            size = n if fair else 2*n
            # Averaging over all matchings gives independent uniform shifts.
            laws = {i:(n,p,fair) for i,p in enumerate(permutations(range(size)))}
            for _ in range(10):
                g = {k:Q(rng.randrange(-10,11),7) for k in NODES}
                values,_ = comparison(g,laws)
                assert sum(values[i] for i in laws)==len(laws)*values['independent']
    xy = grid(lambda x,y:x*y)
    assert assigned(xy,1,[0,1],False)==Q(1,4)
    assert assigned(xy,1,[1,0],False)==Q(-1,4)
    assert assigned(xy,2,[1,0],True)==0
    largest = grid(lambda x,y:abs(x*y))
    assert assigned(largest,2,[0,1],True)==Q(5,16)
    assert assigned(largest,2,[1,0],True)==Q(3,16)
    assert comparison(largest,{})[1][:2]==(Q(1,6),Q(1,3))
    assert comparison(xy,{})[1][-1]=='reversal'
    for args in ((1,[0,0],False),(0,[],True),(2,[0,2],True),(1,[False],True)):
        try:
            list(rectangles(*args))
        except ValueError:
            continue
        raise AssertionError('accepted invalid cell list')
    def corrupt(g,i,j,n):
        return tent(g,i,j,n)+int(n==2)
    with patch('quadrature.tent',corrupt):
        for fn,args in [(direct,(xy,)),(assigned,(xy,1,[0],True))]:
            try:
                fn(*args)
            except ArithmeticError:
                continue
            raise AssertionError('missed quadrature corruption')
    print('PASS exact integration, all small pairings and injected faults')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    test()
