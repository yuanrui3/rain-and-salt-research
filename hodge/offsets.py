"""Compare open-line displacement histograms and registered responses."""
from collections import Counter
from math import hypot, sqrt, fsum


def fields():
    u = (0,0,1,-1,0,0,0,0)
    for local in (u, tuple(-x for x in reversed(u))):
        yield tuple(1+b+x for b in (0,2,1,0) for x in local)


def increments(h, lag=1):
    return tuple(b-a for a,b in zip(h,h[lag:]))


def same_lags(a,b):
    return tuple(k for k in range(1,len(a))
                 if Counter(increments(a,k)) == Counter(increments(b,k)))


def shading(h):
    n = tuple((-x/hypot(x,4),4/hypot(x,4)) for x in increments(h))
    yield 'normal', n
    for side in (1,-1):
        light = (side*0.6,0.8)
        yield 'right' if side==1 else 'left', tuple(
            (max(0.,x*light[0]+z*light[1]),) for x,z in n)


def distance(a,b):
    return sqrt(fsum((x-y)**2 for p,q in zip(a,b) for x,y in zip(p,q))/len(a))


def report():
    a,b = fields()
    print('samples lags matched_lags pairs intervals changed')
    print(len(a),len(a)-1,len(same_lags(a,b)),sum(range(len(a))),len(a)-1,
          sum(x!=y for x,y in zip(increments(a),increments(b))))
    print('response same_histogram rms lower_bound midpoint_max')
    for (name,u),(_,v) in zip(shading(a),shading(b)):
        midpoint = tuple(tuple((x+y)*.5 for x,y in zip(p,q)) for p,q in zip(u,v))
        rms = distance(u,v)
        risk = max(distance(u,midpoint),distance(v,midpoint))
        print(name,int(Counter(u)==Counter(v)),f'{rms:.9f}',f'{rms/2:.9f}',f'{risk:.9f}')


if __name__ == '__main__':
    report()
