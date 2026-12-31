"""Interval arithmetic on one 3 by 3 matrix of physical coefficients."""
from fractions import Fraction as F
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_clock import estimates
from check_noise import exponential


def sub(x,y):
    return x[0]-y[1],x[1]-y[0]


def mul(x,y):
    p = [a*b for a in x for b in y]
    return min(p),max(p)


def size(x):
    return (0 if x[0]<=0<=x[1] else min(map(abs,x))),max(map(abs,x))


def check():
    assert __debug__
    rows = [[(v-e,v+e) for v,e in estimates(12,(0,4,8,12),i)[:3]] for i in range(3)]
    # Signed cofactors by cyclic row and column order.
    def cofactor(i,j):
        a,b = rows[(i+1)%3],rows[(i+2)%3]
        c,d = (j+1)%3,(j+2)%3
        return sub(mul(a[c],b[d]),mul(a[d],b[c]))
    terms = [mul(rows[0][j],cofactor(0,j)) for j in range(3)]
    det = tuple(map(sum,zip(*terms)))
    lo,hi = size(det)
    assert lo>0
    sums = [tuple(map(sum,zip(*(size(cofactor(i,j)) for i in range(3))))) for j in range(3)]
    low = max(s[0] for s in sums)/hi
    high = max(s[1] for s in sums)/lo
    assert F('-0.000933644') < det[0] <= det[1] < F('-0.000933643')
    assert F('2875.35') < low <= high < F('2875.36')
    for k in range(3):
        times = (0,12,18,24) if k==0 else (0,8,12,24)
        reads = dict(zip(times,estimates(24,times,k)))
        gains = []
        for i in range(3):
            # Multiply the midnight rate row by adjugate columns
            # before taking absolute values, so cancellations survive.
            terms = []
            for j,h in enumerate((0,4,8)):
                w,e = reads.get(h,(0,0))
                terms.append(mul((w-e,w+e),cofactor(i,j)))
            gains.append(size(tuple(map(sum,zip(*terms)))))
        lower,upper = map(sum,zip(*gains))
        displayed=('7472.37','3404.69','44.95')[k]
        assert F(displayed)-F('0.005') < lower/hi <= upper/lo < F(displayed)+F('0.005')
        assert displayed in Path(__file__).with_name('Memory.md').read_text()
        print('component',k,float(lower/hi),float(upper/lo))
    print('determinant bounds',*(float(v) for v in det))
    print('inverse infinity norm',float(low),float(high))


def interval(hours, polynomial):
    v,e=exponential(list(map(F,polynomial)),F(hours,48))
    return hours*(v-e),hours*(v+e)


def soil_only():
    assert __debug__
    # In remaining fraction s, afternoon coordinate z is -s on the first
    # integral and 1-2s on the full-day integral.
    m=interval(12,(0,1,3,2))
    day=interval(24,(0,2,-12,16))
    lo,hi=day[0]/m[1],day[1]/m[0]
    assert 0<m[0] and 0<lo<=hi<1
    # The two other morning gains sum to 12*integral(g)-morning soil.
    total=12*(F(1,2)+1+F(1,2))
    assert 2*m[0]>total
    assert F('0.78101341') < lo <= hi < F('0.78101342')
    print('soil restart gain',float(lo),float(hi))
    # Quadratic cardinals at z=0,1/2,1 evaluated on each horizon.
    displayed=iter(('1.480349','7.145427','1.968294'))
    for morning,all_day in [((1,3,2),(0,-2,8)),((0,-4,-4),(0,8,-16)),((0,1,2),(1,-6,8))]:
        a,b=interval(24,all_day)
        v=interval(12,morning)
        products=[k*c for k in (lo,hi) for c in v]
        val=F(next(displayed))
        assert val-F('0.0000005') < a-max(products) <= b-min(products) < val+F('0.0000005')
        print('direct hours',float(a-max(products)),float(b-min(products)))


if __name__=='__main__':
    check()
    soil_only()
