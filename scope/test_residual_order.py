"""Observe all reachable pairs without using offset interval algebra."""
from fractions import Fraction as F
from itertools import product
from residual_order import encode, query


def grid_test():
    grid = (0,1,2,3,39,40,41,42,865,866,867)
    for x,y in product(grid,repeat=2):
        record = encode(F(x,4),F(y,4))
        def pair(d):
            return tuple(min(217,max(0,(z+d+2)//4)) for z in (x,y))
        assert record[:2] == pair(0)
        actual = {pair(d) for d in range(-868,869)}
        predicted = {(i,j) for i,j in product(range(218),repeat=2)
                     if query(record,i,j)}
        assert actual == predicted


def separation_test():
    for d,answers in zip((-1,0,1),((True,False),(False,False),(False,True))):
        for step in (F(1,4),F(1,10**30)):
            record = encode(10+d*step,10)
            assert record == (10,10,d)
            assert (query(record,10,11),query(record,11,10)) == answers
    for bad in (-2,2,True):
        try:
            query((10,10,bad),10,10)
        except ValueError:
            continue
        raise AssertionError('Invalid label accepted')


def witness_test():
    first,second = (41,40),(40,39)
    records = [encode(F(x,4),F(y,4)) for x,y in (first,second)]
    assert records[0] == records[1] == (10,10,1)
    assert query(records[0],11,10)
    def feasible(pair):
        return {d for d in range(-868,869)
                if tuple((z+d+2)//4 for z in pair) == (11,10)}
    assert feasible(first) == {1} and feasible(second) == {2}


def separate_test():
    values = [F(k,32) for k in range(304,336)]
    for x,y in product(values,repeat=2):
        if x < y:
            assert encode(x,x)[:2] == encode(y,x)[:2] == (10,10)
            assert not query(encode(x,x),11,10)
            assert query(encode(y,x),11,10)


witness_test()
separate_test()
grid_test()
separation_test()
print('Checked 121 starting pairs, clipping, threshold ties and three distinct answer patterns.')
