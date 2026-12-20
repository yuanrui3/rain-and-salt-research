"""Registered stamp normals and interval derivatives under common forcing."""
from fractions import Fraction as Q
from functools import lru_cache
from math import factorial

from enclose import Box, S, box, span

EVENTS = {'Dry': 16, 'Hold': 0, 'Wash': 0, 'Left': 28,
          'Right': Q(119, 2), 'Clear': 0}
PHASE = tuple(Q(float.fromhex(s)) for s in (
    '0x1.4fc41aef79335p+2', '0x1.dfc6f79aa9829p+1', '0x1.d0a29ce72e030p+0',
    '0x1.145980d6c374bp-2', '0x1.921fb54442d18p+2'))
WAVES = ((31,17,44), (-19,57,-32), (79,-23,18), (64,82,26))
POINTS = [(x,y) for x in range(-8,9) for y in range(-6,7)]
# All unlisted coordinates have identical responses for every t, even if
# the response itself is nonzero. Differences between histories cancel there.
VARY = [(x,y) for x,y in POINTS if y >= 0 and 4*x*x+9*y*y <= 144]


def sincos(angle):
    """Taylor through degree 22 with remainder bounded by 1/23!."""
    assert abs(angle) <= 128 and factorial(23) > S
    a = box(angle/128)
    si = box(0)
    co = term = box(1)
    for n in range(1,23):
        term = term*a/n
        signed = -term if n%4 in (2,3) else term
        if n%2:
            si += signed
        else:
            co += signed
    si, co = si+Box(-1,1), co+Box(-1,1)
    for _ in range(7):
        si, co = 2*si*co, co*co-si*si
    return si, co


@lru_cache(None)
def waves(x,y):
    u,v = Q(2*x+17,34), Q(2*y+13,26)
    height = dx = dy = box(0)
    for i,(a,b,w) in enumerate(WAVES):
        si,co = sincos(PHASE[-1]*(a*u+b*v)/10+PHASE[i])
        height += co*Q(w,100)
        gradient = si*Q(w,100)/box(a*a+b*b).sqrt()
        dx += a*gradient
        dy += b*gradient
    return height*Q(16,5)-Q(9,10), dx,dy


def clamp(value, derivative):
    lim = 3*S//2
    def cap(x):
        return min(lim,max(-lim,x))
    if value.lo > lim or value.hi < -lim:
        derivative = box(0)
    elif value.lo <= -lim or value.hi >= lim:
        derivative = span(0,derivative)
    return Box(cap(value.lo),cap(value.hi)), derivative


def shader(coefficients,z):
    """Unit normal and its derivative with respect to depth, including z=0+."""
    k,dx,dy = coefficients
    ridge = (k+z*Q(9,5)).tanh()
    f = 1-ridge*ridge
    scale = box('0.65')+f*Q(73,100)
    ds = -2*ridge*f*Q(9,5)*Q(73,100)
    n, dn = [], []
    for d in (dx,dy):
        c, dc = clamp(d*scale,d*ds)
        n.append(z*c*Q(7,50))
        dn.append((c+z*dc)*Q(7,50))
    n.append(box(1))
    dn.append(box(0))
    square = sum(v*v for v in n)
    length = square.sqrt()
    factor = sum(a*b for a,b in zip(n,dn,strict=True))/square
    return tuple(v/length for v in n), tuple(
        (dv-v*factor)/length for v,dv in zip(n,dn,strict=True))


def affine(x,y,stamp,event):
    """Coefficients of depth before clipping. Retention is nonnegative."""
    d = 2 if x <= 0 else 1
    start = (64 if y >= 0 else 0) + (128 if stamp and 4*x*x+9*y*y <= 144 else 0)
    offset, slope = ((0,-8) if x <= 0 else (-9,9)) if y >= 0 else (0,0)
    p = 0 if event == 'Clear' else (Q(1,2) if event == 'Wash' and x <= 0 else 1)
    return (Q(start,d)+offset-EVENTS[event])*p/256, Q(slope,256)*p


def depth(x,y,stamp,event,a,b):
    c,m = affine(x,y,stamp,event)
    l,h = sorted((c+m*a,c+m*b))
    if h <= 0:
        return box(0),box(0)
    if l < 0:
        raise ValueError('split at drying threshold')
    return span(l,h),box(m)


def knots(event):
    cuts = {Q(i,16) for i in range(17)}
    for x,y in POINTS:
        for stamp in (False,True):
            c,m = affine(x,y,stamp,event)
            if m and 0 < -c/m < 1:
                cuts.add(-c/m)
    return sorted(cuts)


@lru_cache(65536)
def branch(x,y,stamp,event,a,b):
    z,m = depth(x,y,stamp,event,a,b)
    if z.hi == 0:
        return (box(0),box(0),box(1)),(box(0),)*3
    n,dn = shader(waves(x,y),z)
    return n,tuple(v*m for v in dn)


@lru_cache(4096)
def field(event,a,b,derivative=False):
    """Return only coordinates needed for distances between responses."""
    out = []
    for x,y in VARY:
        hit,base = (branch(x,y,s,event,a,b)[int(derivative)] for s in (True,False))
        out.extend(v-u for v,u in zip(hit,base,strict=True))
    return tuple(out)
