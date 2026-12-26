"""Two history inputs, one additive offset, two target bytes."""
from fractions import Fraction as F

MAX = F(867,4)


def code(x):
    return (2*min(MAX,max(0,F(x)))+1)//2


def compatible(inputs, targets):
    x = tuple(map(F,inputs))
    k = tuple(targets)
    if len(x)!=2 or len(k)!=2 or any(not 0<=a<=MAX for a in x):
        raise ValueError('Expected two frost inputs and two targets')
    if any(type(b) is not int or not 0<=b<=217 for b in k):
        raise ValueError('Expected integer codes from 0 through 217')
    lower,upper = [],[]
    for a,b in zip(x,k):
        if b:
            lower.append(F(2*b-1,2)-a)
        if b<217:
            upper.append(F(2*b+1,2)-a)
    feasible = not lower or not upper or max(lower)<min(upper)
    candidates = [-217]+[v for v in lower if -217<=v<=217]
    assert feasible == any(tuple(code(a+d) for a in x)==k for d in candidates)
    return feasible
