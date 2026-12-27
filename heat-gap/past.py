"""Recover one interval per visit conditional on the entire record."""
from fractions import Fraction as F
from gap import filter_gap


def smooth(initial,steps):
    lo,hi = map(F,initial)
    if not 0<=lo<=hi:
        raise ValueError('invalid initial interval')
    stack = []
    for c,reading in steps:
        c = F(c)
        result = filter_gap((lo,hi),[(c,reading)])
        if result is None:
            return None
        x,y = (0,hi) if reading is None else reading
        stack.append((lo,hi,c,max(F(0),F(x)),min(hi,F(y))))
        lo,hi = result[0]
    answers = [(lo,hi)]
    for left,right,c,x,y in reversed(stack):
        lo,hi = max(left,x,lo,(1+c)*lo-c*y),min(right,(1+c)*hi-c*x)
        if lo>hi:
            raise ArithmeticError('inconsistent backward projection')
        answers.append((lo,hi))
    return answers[::-1]
