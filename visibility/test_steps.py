"""Exact checks at zero heat, transition boundaries and capped relaxation."""
from fractions import Fraction as Q
from itertools import product
from steps import exact
from inputs import suppression


def test():
    # At a=-1, b=1, lengths 1 and 2 the boundaries are 1, 2 and 5.
    for h,expected in ((-1,'outside'),(0,'outside'),(1,'first'),
                       (2,'second'),(4,'second'),(5,'outside')):
        band,early,late = exact(*map(Q,(h,0,-1,1,1,Q(1,4),1,2)))
        assert band==expected
        if h==1:
            assert late[1]==early[1]==2
            assert early[2]==Q(1,2) and late[2]==Q(5,8)
        if h==2:
            assert early[1]==Q(3,2) and late[1]==1
            assert early[2]==Q(1,2) and late[2]==Q(1,4)
        if h==5:
            assert early==late==(0,0,0,0)
    valid = 0
    for h,a,b,d,k in product(range(-12,25),(-2,-1,0,1,2),(1,2),(0,1),(0,1,2,4)):
        start = Q(h,6)
        r = Q(1,3) if h<0 else Q(0)
        args = (start,r,Q(a),Q(b),Q(d),Q(k),Q(1,4),Q(1,2))
        band,early,late = exact(*args)
        if band=='outside':
            assert early[1:]==late[1:]
        if d==0 and h>=0:
            assert suppression(early[-1],late[-1],Q(1))=='same'
        valid+=1
    assert valid==2960
    for bad in ((0,1,-1,1,1,1,1,2),(0,0,-1,1,1,1,2,1)):
        try:
            exact(*map(Q,bad))
        except ValueError:
            continue
        raise AssertionError('invalid state or time order accepted')


if __name__=='__main__':
    test()
    print('PASS step boundaries and 2960 exact constructed cases')
