"""Length certificates for unions of failing right-closed heat intervals."""
from fractions import Fraction as Q
from layout import order,validate,ZERO,ONE


def witness(left,right):
    if order(left,right)==0 and left==ZERO:
        return Q(0)
    if order(left,right)!=-1:
        raise ValueError('Expected a nonempty interval')
    for k in range(41):
        scale = 10**k
        h = Q(int(left[1]*scale)+1,scale)
        if h<right[0]:
            return h
    raise ArithmeticError('No certified interior witness')


def merged(intervals):
    result = []
    for left,right in sorted(intervals,key=lambda z:z[0][0]):
        validate(left)
        validate(right)
        if order(left,right)!=-1:
            raise ValueError('Separate the singleton at zero')
        if not result or order(result[-1][1],left)<0:
            result.append((left,right))
        elif order(result[-1][1],right)<0:
            result[-1] = result[-1][0],right
    return result


def sweep(intervals):
    # Combine signed starts and ends before testing for component closure.
    events = [(a,1) for a,b in intervals]+[(b,-1) for a,b in intervals]
    events.sort(key=lambda row:row[0][0])
    pieces = []
    i = level = 0
    while i<len(events):
        edge = events[i][0]
        old = level
        while i<len(events) and order(events[i][0],edge)==0:
            level += events[i][1]
            i += 1
        assert level>=0
        if old==0 and level:
            start = edge
        if old and level==0:
            pieces.append((start,edge))
    assert level==0
    return pieces


def bounds(intervals):
    intervals = list(intervals)
    union = merged(intervals)
    assert union==sweep(intervals)
    low = sum((r[0]-l[1] for l,r in union),Q(0))
    high = sum((r[1]-l[0] for l,r in union),Q(0))
    if not 0<=low<=high<=1 or high-low>=Q(1,10**15):
        raise ArithmeticError('Insufficient precision for total length')
    return low,high


def outward(pair):
    scale = 10**15
    a,b = pair
    low,high = int(a*scale),-((-b*scale)//1)
    def show(n):
        return f'{n//scale}.{n%scale:015d}'
    return show(low),show(high)
