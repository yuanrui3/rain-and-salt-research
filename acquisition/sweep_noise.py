"""Lower envelopes of expected squared contrast error on three noise rays."""
from fractions import Fraction as F
from itertools import combinations
from math import sqrt,fsum
import sweep_repair as q

NAMES = 'ACR'


def slopes():
    sums = []
    for _,d in q.designs():
        for row in zip(*d):
            t = [2*j-3 for j in row]
            for drop in range(4):
                keep = t[:drop]+t[drop+1:]
                ss = sum(x*x for x in keep)
                sums.append(F(ss,3*ss-sum(keep)**2))
    h = sum(sums)/len(sums)
    return ((F(13,12),F(1,12)),(F(4,3),F(0)),(F(3,4)+h,h-F(1,4)))


def intercepts(data):
    groups = [[],[],[]]
    for _,d in q.designs():
        a,c = q.old.scores(data,d)
        r = q.repair(data,d,q.weights(d))
        for values,x in zip(groups,(a,c,r)):
            values.extend(map(float,(x*x).flat))
    return tuple(F(fsum(row)/len(row)) for row in groups)


def envelope(offset,rate):
    def winners(t):
        y = [a+b*t for a,b in zip(offset,rate)]
        return ''.join(k for k,v in zip(NAMES,y) if v==min(y))
    points = {F(0)}
    for i,j in combinations(range(3),2):
        if rate[i]!=rate[j]:
            t = (offset[j]-offset[i])/(rate[i]-rate[j])
            if t>0:
                points.add(t)
    points = sorted(points)
    for i,t in enumerate(points):
        at = winners(t)
        after = winners((t+points[i+1])/2 if i+1<len(points) else t+1)
        if i==0 or at!=after or at!=before:
            yield t,at,after
        before = after


def report(check=None):
    coeff = slopes()
    for name,row in zip(NAMES,coeff):
        print(name,*row)
    for mode in ('reference','neural'):
        for byte in (False,True):
            for scale in (1.,.5,.25):
                data = q.old.images(mode,byte,scale)
                intercept = intercepts(data)
                print(mode,'byte' if byte else 'continuous',scale,
                      *(format(float(y),'.10g') for y in intercept))
                for ray,u,v in [('private',1,0),('shared',0,1),('equal',1,1)]:
                    rate = [a*u+b*v for a,b in coeff]
                    events = list(envelope(intercept,rate))
                    if check:
                        check(data,ray,intercept,rate,events)
                    print(ray,*(f'{sqrt(t):.9g}={at}/{after}' for t,at,after in events))


if __name__=='__main__':
    report()
