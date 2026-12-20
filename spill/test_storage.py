"""Exact replay, regrouping, independent boundary updates and transfer controls."""
from fractions import Fraction as F
from itertools import product

from storage import sequence, step


def replay(c,x,events):
    spills,shortfalls = [],[]
    for q in events:
        accepted = min(c-x,q) if q>=0 else -min(x,-q)
        x += accepted
        spills.append(max(q-accepted,0))
        shortfalls.append(max(accepted-q,0))
        assert 0 <= x <= c
    return x,spills,sum(shortfalls)


def examples():
    first = (10,-10,10,-10)
    second = (-10,10,10,-10)
    a,b = [sequence(10,row) for row in (first,second)]
    assert a.read(10,4) == (0,4,0)
    assert b.read(10,4) == (0,10,6)
    for x in range(11):
        assert a.read(10,x) == (0,x,0)
        assert b.read(10,x) == (0,10,10-x)
    records = [(10,10,-10,10,-10),(10,-10,10,10,-10)]
    assert sequence(10,records[0]) == sequence(10,records[1])
    for events,when,final in zip(records,(2,4),(0,10),strict=True):
        block = sequence(10,events)
        for x in range(11):
            assert block.read(10,x) == (0,x+10,0)
        end,spills,unmet = replay(10,0,events)
        assert end == unmet == 0 and spills == [10*int(i==when) for i in range(1,6)]
        actual = replay(10,0,spills[:2]+[-10]+spills[2:])
        z,s,_ = sequence(10,events[:2]).read(10,0)
        _,t,_ = sequence(10,events[2:]).read(10,z)
        predicted = sequence(10,[s,-10,t]).read(10,0)
        assert actual[0] == predicted[0] == final
        assert predicted[1:] == (sum(actual[1]),actual[2])
        assert final+10-actual[2]+sum(actual[1]) == 10


def exhaustive():
    # Integer event sizes give integer knots. Double every amount so even
    # and odd starts probe the knots and the interiors in the original units.
    count = 0
    c = 10
    for size in range(6):
        for row in product((-14,-4,0,6,14),repeat=size):
            block = sequence(c,row)
            assert block == sequence(c,[q//2 for q in row for _ in range(2)])
            for k in range(size+1):
                assert sequence(c,row[:k]).then(c,sequence(c,row[k:])) == block
            for x in range(c+1):
                y,spills,u = replay(c,x,row)
                assert block.read(c,x) == (y,sum(spills),u)
                assert y+sum(spills)-u == x+sum(row)
            count += 1
    return count


def fractions():
    c = F(7,3)
    row = (F(-2,5),F(5,4),F(-1,3),F(2,7))
    block = sequence(c,row)
    for j in range(101):
        x = j*c/100
        y,s,u = replay(c,x,row)
        assert block.read(c,x) == (y,sum(s),u)
    for capacity,x in [(0,0),(-1,0),(3,-1),(3,4)]:
        try:
            step(capacity,0).read(capacity,x)
        except ValueError:
            continue
        raise AssertionError('invalid pond accepted')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    examples()
    fractions()
    print(exhaustive(),'ordered histories and both receiving-pond examples passed')
