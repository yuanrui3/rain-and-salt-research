"""Exact endpoint and contrast checks for reversing two discrete heat steps."""
from fractions import Fraction as Q
from itertools import product

from test_identity import frost


def simulate(h,r,a,b,d,k,durations):
    for t in durations:
        h += a*t
        if h>0:
            h /= 1+b*t
        r = r+min(1,k*t)*(d-r) if h<0 else Q(0)
    z = max(-h,Q(0))
    return h,z,r,frost(z,r)


def formula(h,c,b,d,k,x,y):
    lo,mid,hi = c*x,c*y,c*(x+y+b*x*y)
    u,v = min(1,k*x),min(1,k*y)
    if lo<=h<mid:
        return -b*x*(h-lo)/(1+b*x),-d*u*(1-v)
    if mid<=h<hi:
        return (h-hi)*(1/(1+b*x)-1/(1+b*y)),d*(v-u)
    return 0,0


def family(x,y,a,b,d,k):
    c = abs(a) or Q(1)
    edges = (Q(0),c*x,c*y,c*(x+y+b*x*y))
    points = {*edges,edges[-1]+1}
    for left,right in zip(edges,edges[1:]):
        for i in range(1,5):
            points.add(left+(right-left)*i/5)
    points.update(-z for z in [*points,c*(x+y)])
    mem = [{},{}]
    for h in sorted(points):
        for r in ([Q(0),Q(1,3),Q(1)] if h<0 else [Q(0)]):
            p,q = [simulate(h,r,a,b,d,k,order) for order in ((x,y),(y,x))]
            delta = [u-v for u,v in zip(p,q,strict=True)]
            if a<0:
                assert (delta[0],delta[2])==formula(h,-a,b,d,k,x,y)
                assert delta[1]==-delta[0]
            else:
                assert delta[1:]==[0,0,0]
            for j,previous in enumerate(mem):
                key = delta[j],delta[2]
                # Any pair in this group has exactly equal state contrast.
                # Nonzero common shifts must give identical frost readings
                # in each schedule when deposition and relaxation are positive.
                if not any(key) or not d or not k:
                    assert p[3]==q[3]
                else:
                    assert previous.setdefault(key,(p[3],q[3]))==(p[3],q[3])


def run():
    count = 0
    for (x,y),a,b,d in product([(Q(2,15),Q(4,5)),(Q(1),Q(2)),(Q(1,3),Q(2,5))],
                               map(Q,(-1,0,1)),(Q(1),Q(1,5)),(Q(0),Q(4,5),Q(1))):
        for k in (Q(0),1/(2*y),1/y,(1/y+1/x)/2):
            assert k*x<1
            family(x,y,a,b,d,k)
            count += 1
    def pair(x,y):
        return [simulate(h,Q(0),Q(-1),Q(1),Q(1),Q(1),(x,y)) for h in (Q(3,2),Q(7,2))]
    early,late = pair(Q(1),Q(2)),pair(Q(2),Q(1))
    assert [row[1] for row in early+late]==[Q(7,4),Q(3,4),Q(3,2),Q(1,2)]
    assert all(row[2]==1 for row in early+late)
    assert early[0][3]-early[1][3]!=late[0][3]-late[1][3]
    print('PASS',count,'rational forcing families, phase boundaries and saturation control')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
