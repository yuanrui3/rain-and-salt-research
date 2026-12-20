"""Two allocations of continuous drift. Synthetic checks only."""
from itertools import product
from math import sqrt, isclose


def s(w):
    return w*w*(3-2*w) if w<1 else 1.


def slope(w):
    return 6*w*(1-w) if w<1 else 0.


def value(p):
    w,r = p
    return .85*r*s(w)


def segment(p,q):
    x,r = p
    y,t = q
    cuts = [0.,1.]
    if min(x,y)<1<max(x,y):
        cuts.insert(1,(1-x)/(y-x))
    a = b = 0.
    for low,high in zip(cuts,cuts[1:]):
        half = (high-low)/2
        for sign in (-1,1):
            u = (low+high)/2+sign*half/sqrt(3.)
            w = (1-u)*x+u*y
            a += half*((1-u)*r+u*t)*slope(w)
            b += half*s(w)
    return .85*a,.85*b


def coordinates(p,q):
    x,r = p
    y,t = q
    a,b = sorted((x,y))
    if a==b:
        secant = slope(a)
    elif a>=1:
        secant = 0.
    elif b>1:
        secant = (1-a)**2*(1+2*a)/(b-a)
    else:
        secant = 3*(a+b)-2*(a*a+a*b+b*b)
    return .425*(r+t)*secant,.425*(s(x)+s(y))


def close(a,b):
    assert isclose(a,b,rel_tol=0,abs_tol=1.e-12), (a,b)


def parts(w,d,masks,method):
    # w and d each contain the early and late physical state.
    changes = []
    for (p,q),mask in zip((w,d),masks):
        delta = [b-a for a,b in zip(p,q)]
        g = [mask*z for z in method(p,q)]
        close(sum(x*y for x,y in zip(g,delta)),mask*(value(q)-value(p)))
        changes.append((delta,g))
    (a,g),(b,h) = changes
    c = sum((g[i]+h[i])*(a[i]-b[i]) for i in range(2))/2
    shared = sum((g[i]-h[i])*(a[i]+b[i]) for i in range(2))/2
    early,late = [masks[0]*value(p)-masks[1]*value(q) for p,q in zip(w,d)]
    close(c+shared,late-early)
    return c,shared,late-early


def test():
    points = list(product((0.,.25,.75,1.,1.25),(0.,.5,1.)))
    count = 0
    for p,q in product(points,repeat=2):
        for method in (coordinates,segment):
            for x,y in zip(method(p,q),method(q,p)):
                close(x,y)
            # Two histories sharing the same change, or moving oppositely.
            w = p,q
            for d in (w,w[::-1],(q,q),((.5,.75),(.75,.25))):
                for m in ((1.,1.),(0.,.7),(.25,.5)):
                    a,b,total = parts(w,d,m,method)
                    if d==w:
                        close(a,0)
                    if d==w[::-1]:
                        close(b,0)
                    for swapped in (parts(d,w,m[::-1],method),parts(w[::-1],d[::-1],m,method)):
                        for x,y in zip((a,b,total),swapped):
                            close(x,-y)
                    count += 1
    print('PASS',count,'synthetic decompositions and both swaps')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    test()
