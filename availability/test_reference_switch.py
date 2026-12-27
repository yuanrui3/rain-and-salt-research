"""Compare whole-night selection to every mask of short arrays."""
from fractions import Fraction as Q
from itertools import product
from reference_switch import limits


def brute(a,b):
    def side(t):
        if abs(t)*10**10<=1:
            return 0
        return 1 if t>0 else -1
    n = len(a)
    opts = []
    for mask in product((0,1),repeat=n):
        value = sum((a,b)[j][i] for i,j in enumerate(mask))/n
        opts.append((sum(mask),value))
    d = side(opts[0][1])
    low,high = [f(x for _,x in opts) for f in (min,max)]
    if not d:
        return low,high,0,'undefined'
    lost = min((k for k,x in opts if side(x)!=d),default='impossible')
    rev = min((k for k,x in opts if side(x)==-d),default='impossible')
    return low,high,lost,rev


def check():
    choices = [Q(i,10**10) for i in (-3,-1,0,1,3)]
    for pair in product(choices,repeat=4):
        a,b = pair[:2],pair[2:]
        assert limits(a,b)==brute(a,b)
    for sign in (-1,1):
        a = [Q(sign)]*7
        for vals in [[-2,-2,-2,1,9,3,1],[1]*7,[5,2,-4,0,1,2,-1]]:
            b = [Q(sign*i) for i in vals]
            assert limits(a,b)==brute(a,b)
    for a,b in (([],[]),([1],[])):
        try:
            limits(a,b)
        except ValueError:
            continue
        raise AssertionError('missing nights accepted')


if __name__=='__main__':
    check()
    print('PASS 625 boundary arrays, six seven-night controls and two missing arrays')
