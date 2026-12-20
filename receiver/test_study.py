"""Boundary conditions, reversal and source integrity for the receiver test."""
from fractions import Fraction as F
from itertools import product
from study import CUTS, classify, check_decision, loss, readings, display


def synthetic():
    examples = [F(1),F(11,10),F(2)]
    for t,l,u in product((F(0), *CUTS),examples,examples):
        if l>u:
            continue
        for x in (F(1),F(10),l*(1+t)/(1-t),u*(1+t)/(1-t)):
            observed = classify(x,F(1),l,u,t)
            check_decision(x,F(1),l,u,t,observed)
            k = F(13,10**40)
            assert classify(x*k,k,l,u,t)==observed
            assert loss(x*k,k,u)==loss(x,F(1),u)
            # Reverse the readings and invert the directed restriction.
            assert loss(x,F(1),u)==max(F(0),(x/u-1)/(x/u+1))
            assert loss(F(1),x,1/u)==0 or loss(x,F(1),u)==0
    check_decision(F(3),F(2),F(2),F(2),F(0),'compatible')
    check_decision(F(3),F(2),F(3,2),F(2),F(0),'unresolved')
    check_decision(F(3),F(2),F(1),F(5,4),F(0),'excluded')
    assert classify(F(1),F(1),F(1),F(1),F(0))=='compatible'
    assert classify(F(100),F(1),F(1),F(2),F(1,2))=='excluded'
    assert classify(F(5,4),F(1),F(5,4),F(3,2),F(0))=='unresolved'
    for invalid in ((1,2,1,1,0),(1,0,1,1,0),(1,1,2,1,0),(1,1,1,1,1)):
        try:
            classify(*invalid)
        except ValueError:
            continue
        raise AssertionError('invalid comparison accepted')
    assert display(F(1,3),False)=='33.333333' and display(F(1,3),True)=='33.333334'


def corruptions():
    text = 'header\n'+''.join(f'S{i} 700 294 1/10 1/10 45 0 70 60\n' for i in (1,2,3))
    assert set(readings(text).values())=={F(11,9)}
    for before,after in [('S2','S1'),('S3','S4'),('700','900'),('294','293'),
                         ('1/10','1/11'),('45 0 70 60','70 60 45 0'),('1/10 1/10','1 1')]:
        try:
            readings(text.replace(before,after,1))
        except AssertionError:
            continue
        raise AssertionError('modified record accepted')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    synthetic()
    corruptions()
    print('PASS synthetic ratio decisions, rounding, reversed order and seven source changes')
