"""A sufficient condition for a strictly positive discrete liquid path."""
from fractions import Fraction as F
from itertools import product
from math import nextafter,inf,isfinite
from unittest.mock import patch
import liquid_product as p
import liquid_return as r


def guard(h,seconds,a,b):
    # The study uses whole seconds. Subtracting 1800 is exact in this domain.
    if not (0<seconds<=2**52 and float(seconds).is_integer() and
            all(map(isfinite,(h,a,b))) and h>0 and b>0):
        return False,0
    x = float(h)
    a,b = float(a),float(b)
    count = 0
    while seconds>0:
        count += 1
        dt = min(1800,seconds)/3600
        seconds -= 1800
        lo,hi = nextafter(dt,-inf),nextafter(dt,inf)
        pulse = nextafter(a*(lo if a>=0 else hi),-inf)
        numerator = nextafter(x+pulse,-inf)
        divisor = nextafter(1+nextafter(b*hi,inf),inf)
        if not (0<numerator<inf and 0<divisor<inf):
            return False,count
        x = nextafter(numerator/divisor,-inf)
        if not 0<x<inf:
            return False,count
    return True,count


def strict(h,seconds,a,b):
    x = F(h)
    y = float(h)
    for off in range(0,int(seconds),1800):
        dt = F(min(1800,int(seconds)-off),3600)
        x = (x+F(a)*dt)/(1+F(b)*dt)
        y = (y+a*float(dt))/(1+b*float(dt))
        if not (x>0 and y>0):
            return False
    return True


def probes():
    rows = list(r.z.cases())
    groups = product((F(1,2),F(1),F(2),F(4)),range(2,13),(0,900))
    counts = [0]*9
    for b,n,tail in groups:
        q = 1+b/2
        center = float((q**n-1)/b+F(tail,3600)*q**n)
        for h in (nextafter(center,-inf),center,nextafter(center,inf)):
            side,used,actual,exact,old = rows.pop(0)
            assert side==int(h>center)-int(h<center)
            keep = False
            if used:
                keep,cost = guard(h,1800*n+tail,-1.,float(b))
                counts[0] += cost
                assert not keep or strict(h,1800*n+tail,-1.,float(b))
            counts[1] += int(keep)
            output = actual if keep else old
            sim = r.extend(output,False)
            for j,ref in enumerate((exact,old)):
                idx = 2+3*j
                counts[idx] += int(keep and ref[0]<=0)
                counts[idx+1] += int(not keep and ref[0]>0)
                counts[idx+2] += int(output[1]!=ref[1])
                if any(r.differences(sim,r.extend(ref,j==0))):
                    counts[-1] += 1
    assert not rows
    return counts


def report():
    original = p.liquid
    iterations = []
    def screened(h,seconds,a,b):
        end = original(h,seconds,a,b)
        for i in range(len(end)):
            if end[i]>0:
                args = tuple(map(float,(h[i],seconds[i],a[i],b[i])))
                keep,cost = guard(*args)
                iterations.append(cost)
                assert not keep or strict(*args)
                if not keep:
                    end[i] = 0.
        return end
    with patch.object(p,'liquid',screened):
        p.report()
    print('training guards',len(iterations),sum(iterations))
    print('probes',*probes())


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    report()
