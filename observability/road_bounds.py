"""Sharp scalar film bounds for matched point samples, with space and time rates."""
from itertools import product
from fractions import Fraction as Q
from math import isfinite


def bounds(records,query,spatial,temporal):
    """One spatial coordinate, one time coordinate, closed reading intervals."""
    records = tuple(records)
    if (not records or not all(map(isfinite,[spatial,temporal])) or min(spatial,temporal)<0
            or len(query)!=2 or not all(map(isfinite,query))):
        raise ValueError('expected a nonempty record and nonnegative rates')

    def dist(a,b):
        return spatial*abs(a[0]-b[0])+temporal*abs(a[1]-b[1])

    for a,lo,hi in records:
        if len(a)!=2 or not all(map(isfinite,[*a,lo,hi])) or lo<0 or lo>hi:
            raise ValueError('inconsistent interval')
    for a,lo,hi in records:
        if any(lo>top+dist(a,b) for b,_,top in records):
            raise ValueError('the readings admit no common field')
    lower = max(0,max(lo-dist(a,query) for a,lo,_ in records))
    upper = min(hi+dist(a,query) for a,_,hi in records)
    return lower,upper


def bands(interval,thresholds):
    a,b = interval
    if (not all(map(isfinite,[a,b,*thresholds])) or a<0 or b<a
            or not thresholds or thresholds[0]<=0 or list(thresholds)!=sorted(set(thresholds))):
        raise ValueError('invalid interval or thresholds')
    rank = lambda x: sum(x>=t for t in thresholds)
    return tuple(range(rank(a),rank(b)+1))


def exhaustive():
    # Direct enumeration on a 2 x 2 space-time lattice. Paths between
    # opposite corners are constrained only by horizontal and vertical edges.
    cells = list(product(range(2),repeat=2))
    boxes = [(lo,hi) for hi in range(3) for lo in range(hi+1)]
    cases = infeasible = 0
    for dx,dt in product(range(3),repeat=2):
        feasible = [(a,b,c,d) for a,b,c,d in product(range(7),repeat=4)
                    if abs(a-b)<=dt and abs(c-d)<=dt and abs(a-c)<=dx and abs(b-d)<=dx]
        for a,b,d in product(boxes,repeat=3):
            constraints = list(zip((0,1,3),(a,b,d)))
            records = [(cells[k],lo,hi) for k,(lo,hi) in constraints]
            possible = {v[2] for v in feasible if all(lo<=v[k]<=hi for k,(lo,hi) in constraints)}
            cases += 1
            try:
                lo,hi = bounds(records,cells[2],dx,dt)
            except ValueError:
                assert not possible
                infeasible += 1
                continue
            assert possible==set(range(lo,hi+1))
    return cases,infeasible


def segment(m,t,r,a,b):
    if not all(map(isfinite,[m,t,r,a,b])) or min(m,t,b)<0 or min(r,a)<=0:
        raise ValueError('expected a valid film, lag, positive radius and spatial rate')
    rem = m-b*t
    width = a*r
    lo = 0 if rem<=0 else rem**2/(2*width) if rem<width else rem-width/2
    return lo,m+b*t+width/2


def check_segment():
    assert segment(55,Q(3,4),Q(4,5),8,4)==(Q(244,5),Q(306,5))
    # Exact trapezoids. Insert all changes of slope between the endpoints.
    for m,t,r,a,b in product(range(7),range(3),range(1,4),range(1,4),range(3)):
        points = sorted({-r,r,0,min(r,max(0,Q(m-b*t,a))),max(-r,min(0,-Q(m-b*t,a)))})
        value = [bounds([((0,t),m,m)],(x,0),a,b) for x in points]
        for k,want in enumerate(segment(Q(m),t,Q(r),a,b)):
            integral = sum(Q(y-x)*(p[k]+q[k])/2
                           for x,y,p,q in zip(points,points[1:],value,value[1:]))
            assert integral/(2*r)==want


def run():
    check_segment()
    # Invented values and acquisition distances. No measured readings.
    asphalt,cobble,concrete = (10,25,50),(10,25,75),(10,60,200)
    assert [bands((55,55),c) for c in (asphalt,cobble,concrete)]==[(3,),(2,),(1,)]
    query = (0,0)
    for distance,expected in [(Q(15,2),(52,58)),(30,(43,67))]:
        later = (0,distance/Q(10))
        interval = bounds([(later,55,55)],query,8,4)
        assert interval==expected
        print('distance_m',float(distance),'interval_um',*map(int,interval),
              'asphalt',bands(interval,asphalt),'concrete',bands(interval,concrete))
    other = bounds([((Q(1,4),Q(3,4)),54,56)],query,8,4)
    assert other==(49,61)
    assert bands(other,asphalt)==(2,3) and bands(other,concrete)==(1,2)
    assert bands((49,50),asphalt)==(2,3) and bands((50,50),asphalt)==(3,)
    assert bounds([((0,3),55,55),((0,1),54,54)],query,8,4)==(50,58)
    # Both endpoint choices are individually attainable, but not together.
    obs = [((0,1),55,55)]
    assert bounds(obs,(0,0),8,4)[0]==51
    assert bounds(obs,(0,Q(1,4)),8,4)[1]==58
    rejected = [lambda: bounds(obs+[((0,0),51,51),((0,Q(1,4)),58,58)],query,8,4),
                lambda: bounds([((0,0),0,1),((0,0),2,3)],query,1,1),
                lambda: bounds(obs,query,float('nan'),0),
                lambda: bounds(obs,(0,float('inf')),1,1),
                lambda: bounds([((0,0),2,1)],query,0,0),
                lambda: bands((10,11),(10,10,30)),
                lambda: segment(55,1,0,8,4),
                lambda: segment(55,-1,1,8,4)]
    for check in rejected:
        try:
            check()
        except ValueError:
            continue
        raise AssertionError('accepted a contradictory or invalid case')
    counts = exhaustive()
    assert counts==(1944,420)
    print('lattice_tests infeasible',*counts)


if __name__=='__main__':
    run()
