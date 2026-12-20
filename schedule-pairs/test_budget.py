"""Independent enumeration, tie boundaries, and four-cell arithmetic."""
from fractions import Fraction as Q
from itertools import product

from budget import limits, crossing, exact_counts, TIE, sign


def arithmetic(row):
    w,d,u,v = row
    h,s,i = (w-d+u-v)/4, (-w-d+u+v)/4, (-w+d+u-v)/4
    assert (w-d,u-v) == (2*(h-i),2*(h+i))
    assert (w-v,u-d) == (2*(h-s),2*(h+s))
    assert ((w-d)**2+(u-v)**2)/2 == 4*(h*h+i*i)
    assert ((w-v)**2+(u-d)**2)/2 == 4*(h*h+s*s)
    assert (w-d+u-v)/2 == (w-v+u-d)/2 == 2*h


def exhaustive(pairs):
    a,b = zip(*pairs,strict=True)
    n = len(a)
    all_scores = [[] for _ in range(n+1)]
    for z in product((0,1),repeat=n):
        all_scores[sum(z)].append(Q(sum(pair[j] for pair,j in zip(pairs,z,strict=True)),n))
    scores = [(min(r),max(r)) for r in all_scores]
    assert scores == exact_counts(a,b)
    initial,loss,reverse = crossing(a,b)
    assert initial == sign(scores[0][0])
    found = [None,None]
    for k,(lo,hi,left,right) in enumerate(limits(a,b)):
        assert lo == min(x for x,y in scores[:k+1])
        assert hi == max(y for x,y in scores[:k+1])
        for value,chosen in ((lo,left),(hi,right)):
            assert len(set(chosen)) == len(chosen) <= k
            assert value == Q(sum(p[int(j in chosen)] for j,p in enumerate(pairs)), n)
        if initial:
            direction = sign(hi if initial<0 else lo)
            if direction != initial and found[0] is None:
                found[0] = k
            if direction == -initial and found[1] is None:
                found[1] = k
    assert found == [None if x is None else len(x) for x in (loss,reverse)]


def constructed():
    matched = ((0,1),(2,3))
    opposite = ((0,3),(2,1))
    for cells,expected in (((6,6,2,2),(0,2,1)),((5,4,5,4),(Q(1,2),)*3)):
        # Half-millimetre units with zero reference contrast.
        predicted = [Q(v,2) for v in cells]
        losses,means,endpoints = [],[],[]
        for pairs in (matched,opposite,matched+opposite):
            errors = [predicted[i]-predicted[j] for i,j in pairs]
            losses.append(sum(map(abs,errors))/len(errors))
            means.append(sum(errors)/len(errors))
            endpoints.append(sum(abs(predicted[k]-2) for pair in pairs for k in pair)
                             /(2*len(pairs)))
        assert tuple(losses)==expected and len(set(means))==len(set(endpoints))==1


def run():
    constructed()
    for row in product((-1,0,1), repeat=4):
        arithmetic(tuple(map(Q,row)))
    cases = ((0,0),(1,-2),(-1,2),(1,1),(-2,-1),(0,-1))
    for pairs in product(cases,repeat=4):
        exhaustive(pairs)
    assert crossing([1,1,1],[-2,-2,1]) == (1,(0,),(0,1))
    assert crossing([-1,-1,-1],[2,2,-1]) == (-1,(0,),(0,1))
    assert crossing([TIE],[2]) == (0,None,None)
    assert crossing([1],[-TIE]) == (1,(0,),None)
    assert crossing([1],[TIE+Q(1,10**16)]) == (1,None,None)
    for a,b in (([],[]),([1],[1,2])):
        try:
            crossing(a,b)
        except ValueError:
            continue
        raise AssertionError('invalid input accepted')
    print('PASS 81 residual examples, 1296 budget cases and exact tie boundaries')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
