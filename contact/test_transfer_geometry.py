"""Exact stress tests for the off-centre certificate on synthetic curves."""
from fractions import Fraction as Q
from itertools import product
from transfer_bound import margins


def dot(x,y):
    return sum(u*v for u,v in zip(x,y,strict=True))


def sub(x,y):
    return tuple(u-v for u,v in zip(x,y,strict=True))


def squared(x,y):
    d = sub(x,y)
    return dot(d,d)


def test():
    # Four linear segments. All velocities lie in a common acute cone.
    vectors = ((1,-1),(2,0),(1,1))
    cases = signs = positive = 0
    for path in product(vectors,repeat=4):
        k = min(dot(u,v) for u,v in product(path,repeat=2))
        pts = [(Q(0),Q(0))]
        for u in path:
            pts.append(tuple(x+Q(y,4) for x,y in zip(pts[-1],u,strict=True)))
        a,b = pts[0],pts[-1]
        m = tuple(x/2 for x in b)
        for p in product(range(-1,3),repeat=2):
            v = sub(p,m)
            projections = [dot(v,u) for u in path]
            l,h = min(projections),max(projections)
            extra = margins(Q(1),k,l,h)
            endpoint = max(squared(p,a),squared(p,b))
            assert endpoint == squared(b,a)/4 + dot(v,v) + abs(dot(v,b))
            # Squared distance is convex on each segment, so every
            # continuous maximum is captured by one of these vertices.
            worst = max(squared(p,t) for t in pts)
            assert endpoint <= worst <= endpoint+extra
            signs += int(extra==0)
            positive += int(worst>endpoint)
            cases += 1
    assert cases==1296 and signs>0 and positive>0
    print('PASS',cases,'constructed paths and centres,',signs,'certified,',
          positive,'strict interior maxima')


if __name__ == '__main__':
    test()
