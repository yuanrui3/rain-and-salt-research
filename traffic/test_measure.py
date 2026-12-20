"""Synthetic shape, rounding, spacing, missing-value and tie checks."""
from fractions import Fraction as Q
from itertools import product
from measure import discrepancy, interval
from verify import certificate, verify_witness
from test_support import solve


def check(times,boxes):
    for convex in (False,True):
        d,w = discrepancy(dict(zip(times,boxes)),convex)
        lo,hi = zip(*boxes)
        width,_ = certificate(times,lo,hi,convex)
        assert width==d
        verify_witness(times,lo,hi,d,','.join(map(str,w)) or '-',convex)
        if convex:
            assert d==solve(times,boxes)


def main():
    for values,t,amount,w in [
        ([2,2,2],[0,1,2],0,()),
        ([7,5,1],[0,1,3],0,()),
        ([0,1,2],[0,1,2],1,(0,2)),
        ([8,7,0],[0,1,2],Q(3,2),(0,1,2)),
        ([8,7,0],[0,1,4],Q(1,2),(0,1,4)),
        ([8,0],[0,4],0,()),
        ([0,4,0],[0,1,2],2,(0,1)),
        ([0,3,0,3],[0,1,2,3],Q(3,2),(0,1))]:
        boxes = [(Q(v),Q(v)) for v in values]
        assert discrepancy(dict(zip(t,boxes)),True)==(amount,w)
        check(t,boxes)
    wide = interval('1.20',True)
    narrow = interval('1.200',True)
    assert wide==(1195,1205) and narrow==(Q(2399,2),Q(2401,2))
    assert interval('1.200',False)==(1200,1200)
    check([0,5,15],[wide,interval('1.206',True),narrow])
    options = [(Q(v)-w,Q(v)+w) for v in range(3) for w in (0,Q(1,2))]
    for boxes in product(options,repeat=4):
        check([0,1,2,3],boxes)
        check([0,1,5,10],boxes)
    print('PASS shape fixtures, mixed precision and 5184 exact envelope comparisons')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    main()
