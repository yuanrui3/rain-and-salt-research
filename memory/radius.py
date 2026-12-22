"""Enclose the optimum over a pair of scalar endpoints by bisection."""
import heapq
from math import sqrt
import numpy as np

EPS = 1e-11


def curve(h,b):
    def sample(x):
        t = np.tanh(h+1.8*x)
        value = np.empty(len(h)+1)
        slope = np.empty_like(value)
        value[0],slope[0] = x,1
        value[1:] = (.09+x*(b+.1088*t))/8
        slope[1:] = (b+.1088*(t+1.8*x*(1-t*t)))/8
        return value,slope
    return sample


def response(sample,point):
    u,v = point
    return sample(v)[0]-sample(u)[0]


def objective(A,B,C):
    return max(np.linalg.norm(A-C),np.linalg.norm(B-C))


def box(sample,A,B,centre,half):
    u,v = centre
    a,b = half
    U,du = sample(u)
    V,dv = sample(v)
    C = V-U
    m,d = (A+B)/2,(A-B)/2
    size = np.linalg.norm(d)
    r = C-m
    J = np.column_stack((-du,dv))
    step = np.linalg.lstsq(J,-r,rcond=None)[0]
    delta = np.clip(step,-half,half)
    near = r + J@delta
    err = .55*(a*a+b*b)
    def support(q):
        length = np.linalg.norm(q)
        if length < 1e-15:
            return 0.
        projected = abs(q@r) - a*abs(q@du) - b*abs(q@dv)
        return max(0.,projected/length - err - EPS)
    along = support(d)
    dist = max(along,support(near),abs(r[0])-a-b-EPS)
    lower = sqrt(size**2 + dist**2 + 2*size*along)-EPS
    point = tuple(np.clip(centre+delta,0.,1.))
    best = min((objective(A,B,C),tuple(centre)),
               (objective(A,B,response(sample,point)),point))
    if lower > best[0]+EPS:
        raise ArithmeticError('inconsistent local bound')
    return lower,best


def search(sample,pa,pb,limit=4096,tolerance=1e-5):
    pa,pb = np.asarray(pa,float),np.asarray(pb,float)
    A,B = response(sample,pa),response(sample,pb)
    base = np.linalg.norm(A-B)/2
    best = min((objective(A,B,response(sample,p)),tuple(p)) for p in (pa,pb,(pa+pb)/2))
    queue = []
    serial = 0
    def push(c,h):
        nonlocal best,serial
        low,trial = box(sample,A,B,c,h)
        best = min(best,trial)
        if low < best[0]+EPS:
            heapq.heappush(queue,(low,serial,c,h))
            serial += 1
    push(np.full(2,.5),np.full(2,.5))
    for count in range(limit+1):
        low = max(base,min(best[0],queue[0][0] if queue else best[0]))
        if best[0]-low+2*EPS <= tolerance or count==limit or not queue:
            return base,max(0.,low-base-EPS),best[0]-base+EPS,count,best[1]
        _,_,c,h = heapq.heappop(queue)
        axis = int(h[1]>h[0])
        half = h.copy()
        half[axis] /= 2
        for sign in (-1,1):
            centre = c.copy()
            centre[axis] += sign*half[axis]
            push(centre,half)
    raise ArithmeticError('failed to stop')
