"""Constructed face, tie and cancellation controls only."""
from fractions import Fraction as F
from faces import extrema, evaluate


def run():
    half = (F(1,2),)*2
    # High response (2,-2), low response (1,1). Both pure gaps are +3.
    g = [[3,-5],[-5,3]]
    low,high,singular,count = extrema(g)
    assert low==(-1,half) and high==(3,(1,0)) and (singular,count)==(0,3)
    assert extrema([[3,5],[5,3]])[:2]==((3,(1,0)),(4,half))
    assert extrema([[1,-1],[-1,1]])[0]==(0,half)
    assert extrema([[1,1],[1,1]])==((1,(1,0)),(1,(1,0)),1,2)
    assert extrema([[0]])==((0,(1,)),(0,(1,)),0,1)
    triple = [[3,-5,3],[-5,3,-5],[3,-5,3]]
    lo,hi,singular,count = extrema(triple)
    assert lo==(-1,(*half,0)) and hi==(3,(1,0,0)) and singular==2
    assert count==5
    boundary = [[3,-5,6],[-5,3,6],[6,6,10]]
    assert extrema(boundary)[0]==(-1,(*half,0))
    for a in (g,triple,boundary):
        lo,hi,*_ = extrema(a)
        assert evaluate(a,lo[1])==lo[0] and evaluate(a,hi[1])==hi[0]
        neg = [[-x for x in row] for row in a]
        assert extrema(neg)[:2]==((-hi[0],hi[1]),(-lo[0],lo[1]))
    for bad in ([],[[1,2]],[[1,2],[3,4]]):
        try:
            extrema(bad)
        except ValueError:
            continue
        raise AssertionError(bad)
    print('PASS invented cancellations, ties, boundaries, singular faces and exchange')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
