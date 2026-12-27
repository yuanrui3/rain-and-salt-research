"""Independent enumeration for a small finite set of single-lamp choices."""
from fractions import Fraction as F
from itertools import combinations,product
from lamp_mass import boundary, read, LAMPS


def knots(values):
    # At k/n distance bound, replace any k slots in a uniform n-slot list.
    a = list(values.values())
    n = len(a)
    return [max((sum(a)-sum(d)+k*max(a))/F(n) for d in combinations(a,k))
            for k in range(n)]


def check(values,goal):
    actual = boundary(values,goal)
    y = knots(values)
    n = len(y)
    if y[-1]<goal:
        assert actual is None
        return None
    distance,p = actual
    assert set(p)==set(values) and min(p.values())>=0 and sum(p.values())==1
    assert sum(abs(v-F(1,n)) for v in p.values())/2==distance
    assert sum(values[k]*p[k] for k in p)==max(y[0],goal)
    if y[0]>=goal:
        assert distance==0
    else:
        j = next(i for i,v in enumerate(y) if v>=goal)
        assert distance==(j-1+(goal-y[j-1])/(y[j]-y[j-1]))/n
        def best(t):
            pos = min(n-2,int(t*n))
            return y[pos]+(t*n-pos)*(y[pos+1]-y[pos])
        assert best(distance/2)<goal
        if goal<max(values.values()):
            right = j if distance<F(j,n) else j+1
            assert best((distance+F(right,n))/2)>goal
    return distance


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    assert check(dict(a=0,b=0),0)==0
    assert check(dict(a=-1,b=-1),0) is None
    assert check(dict(a=-3,b=-2,c=1),1)==F(2,3)
    assert check(dict(a=-3,b=-2,c=1),F(1,2))==F(1,2)
    for v,g in product(product(range(-2,3),repeat=4),range(-3,4)):
        check(dict(enumerate(v)),F(g,2))
    header = 'x y lamp full compact signed_full signed_compact neg_full neg_compact neg_ref near_full near_compact near_ref'
    body = [f'{x} {y} {k} 0.02 0.03 0 0 0 0 0 0 0 0' for x,y,k in product(range(4),range(4),LAMPS)]
    def parse(lines):
        return read('\n'.join([header,*lines]))
    assert all(v==F(1,100) for row in parse(body).values() for v in row.values())
    for bad in (body[:-1],body+[body[0]],['8'+body[0][1:]]+body[1:],
                [body[0].replace('0.02','-1')]+body[1:],
                [body[0].replace(LAMPS[0],'other')]+body[1:]):
        try:
            parse(bad)
        except ValueError:
            continue
        raise AssertionError('invalid input accepted')
    print('PASS constructed lamp table and five rejected mutations')
    print('PASS 4375 exact four-lamp cases and four edge cases')
