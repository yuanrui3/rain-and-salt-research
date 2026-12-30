"""Synthetic sensitivity to which prefix a deterministic predictor receives."""
from fractions import Fraction as Q
from itertools import product
from choice_cost import minimum


def project(station, temperatures, end):
    # Millimetres are not used. Each rate is in micrometres per hour.
    assert station[0] == 0 and len(station) == len(temperatures) == 3
    result = []
    for i in range(2):
        duration = min(3600,max(0,end-3600*i))
        if duration:
            u = Q(duration,3600)
            rate = (1-u)*station[i]+u*station[i+1]
            depth = (station[i]+rate)*u/2
            temp = (1-u)*temperatures[i]+u*temperatures[i+1]
            result.append((duration,rate,depth,temp))
    return tuple(result)


def verify(paths, separate):
    assert (paths[0] != paths[1]) == separate
    choices = {}
    for bits in product((False,True),repeat=2):
        if not separate and bits[0] != bits[1]:
            try:
                minimum((1,3),[(paths,bits)])
            except ValueError:
                continue
            raise AssertionError('different predictions on identical prefixes')
        choices[bits] = int(bits[0]+3*bits[1] > 2)
    assert len(choices) == (4 if separate else 2)
    for original,winner in choices.items():
        costs = minimum((1,3),[(paths,original)])
        assert costs[winner] == 0
        alternative = min((a!=original[0])+3*(b!=original[1])
                          for (a,b),k in choices.items() if k != winner)
        assert costs[1-winner] == alternative == (3 if separate else 4)


def check():
    temp = (12000,13000,14000)
    station = (0,0,0)
    a = project(station,temp,1800)
    b = project((0,1,0),temp,1800)
    assert a[0][2] == 0 and b[0][2] == Q(1,8)
    assert round(Q(1,2)) == 0
    verify((a,b),True)
    verify(((0,),(0,)),False)
    for close in (1800,3600,5400):
        pair = tuple(project(path,temp,close) for path in (station,(0,0,2)))
        verify(pair,close>3600)
        pair = tuple(project(station,s,close) for s in (temp,(12000,13000,14002)))
        verify(pair,close>3600)
    assert pair[1][-1][-1]-pair[0][-1][-1] == 1


if __name__ == '__main__':
    check()
    print('PASS partial interval, endpoint and suffix controls')
