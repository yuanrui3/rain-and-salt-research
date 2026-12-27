"""Exact equal-gap phase controls in squared byte units."""
from fractions import Fraction as F
from math import sqrt
from itertools import product


def signal(start,k):
    # At the 16 interval midpoints evaluate floor(x+u).
    def code(level,t):
        return (2*(1600+level)+2*t+1)//32
    return [code(start+k,t)-code(start,t) for t in range(16)]


def compare(i,j,k):
    a,b = signal(i,k),signal(j,k)
    shared = F(sum((x-y)**2 for x,y in zip(a,b)),16)
    separate = F(sum((x-y)**2 for x,y in product(a,b)),256)
    overlap = F(max(0,k-abs(i-j)),16)
    assert shared-separate == 2*(F(k,16)**2-overlap)
    return shared,separate


def main():
    for t in range(17):
        z = (100+t/16)/255
        x = sqrt(1-z*z)
        assert z > 0 and abs(x*x+z*z-1)<1e-15 and abs(255*z-(100+t/16))<1e-12
    assert compare(0,4,4)==(F(1,2),F(3,8))
    assert compare(0,0,4)==(0,F(3,8))
    diffs = []
    for k in range(1,16):
        for i,j in product(range(17-k),repeat=2):
            shared,separate = compare(i,j,k)
            diffs.append(shared-separate)
    print('lower equal higher min max')
    print(sum(x<0 for x in diffs),diffs.count(0),sum(x>0 for x in diffs),min(diffs),max(diffs))


if __name__=='__main__':
    main()
