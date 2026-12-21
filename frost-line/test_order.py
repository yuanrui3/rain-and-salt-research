"""Independent controls for ordered line fits and reversals."""
from fractions import Fraction as F
from itertools import product
from order import evaluate, decision, separated, tighten, independent


def exact(values):
    return [[(F(x),F(x))]*3 for x in values]


def exhaustive():
    # For integer endpoints an ordered solution can be rounded down.
    # Enumerate all values directly without an interval propagation algorithm.
    intervals = [(a,b) for a in range(3) for b in range(a,3)]
    predicates = {
        ('up',None): lambda a,b,c,d: a<=b<=c<=d,
        ('down',None): lambda a,b,c,d: a>=b>=c>=d,
        ('peak',1): lambda a,b,c,d: a<=b>=c>=d,
        ('peak',2): lambda a,b,c,d: a<=b<=c>=d,
        ('valley',1): lambda a,b,c,d: a>=b<=c<=d,
        ('valley',2): lambda a,b,c,d: a>=b>=c<=d,
        ('temp_up',None): lambda a,b,c,d: c<=a==d<=b,
        ('temp_down',None): lambda a,b,c,d: c>=a==d>=b,
    }
    checked = 0
    for bounds in product(intervals, repeat=4):
        values = list(product(*(range(a,b+1) for a,b in bounds)))
        rows = [[cell]*3 for cell in bounds]
        for key,predicate in predicates.items():
            brute = [v for v in values if predicate(*v)]
            result,_ = tighten(rows,[1,2,0,1],*key)
            pairs = [r[0] for r in result]
            assert bool(brute)==all(a<=b for a,b in pairs)
            if brute:
                assert pairs==[(min(col),max(col)) for col in zip(*brute)]
            checked += 1
    assert checked==10368


def run():
    exhaustive()
    rows = exact([0,2,2,1])
    temp = [0,2,2,1]
    result = evaluate(rows,temp)
    assert result['peak',1]==result['peak',2]==(True,True)
    assert result['temp_up',None]==(True,True)
    for k in [('valley',1),('valley',2),('up',None),('down',None),('temp_down',None)]:
        assert result[k]==(False,False)
    assert decision(rows,[0,2,1,1],'temp_up',None)==(False,False)
    assert evaluate(exact([2,2,2]),[2,2,2]) is None
    # Two exact endpoints force a diagonal line. The intermediate
    # coordinates can rise individually but require fractions 1/2 then 1/3.
    cross = exact([0])+[[(3,3),(0,5),(0,6)],[(0,5),(2,2),(0,6)]]+exact([6])
    cross = [[(F(a),F(b)) for a,b in r] for r in cross]
    assert separated(cross)
    assert evaluate(cross,[0,1,2,3])['up',None]==(True,False)
    assert decision(cross,[0,2,1,3],'temp_up',None)==(True,True)
    assert decision(cross,[0,1,1,3],'temp_up',None)==(True,False)
    # A tie across three visits must propagate through both endpoints.
    ties = [[(F(a),F(b))]*3 for a,b in [(0,4),(1,5),(3,7),(6,6)]]
    bounded,_ = tighten(ties,[0,0,0,1],'temp_up',None)
    assert all(r==[(3,4)]*3 for r in bounded[:3])
    assert bounded==independent(ties,[0,0,0,1],'temp_up',None)
    assert decision(ties,[0,0,0,1],'temp_up',None)==(True,True)
    print('PASS plateau, ties, reversed visits, sign ambiguity and separate versus joint fits')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
