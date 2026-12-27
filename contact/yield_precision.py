"""Exact minimax separation and a stable adaptive reader for bounded errors."""
from fractions import Fraction as Q
from yield_archive import validate
from yield_real import collision


def distance(n,p,c):
    validate(n,p,c)
    if not n or not p:
        raise ValueError('Only one response function')
    return min(Q(1),Q(max(1,c-(n-1)*(p-1)),n))


def closest(n,p,c):
    if distance(n,p,c)==1:
        return (0,)*n,(1,)+(0,)*(n-1)
    return collision(n,p,c)


def nearest(x):
    if type(x) not in (int,Q):
        raise ValueError('Use exact rational readings')
    if (2*x)%2==1:
        raise ValueError('Rounding tie')
    return int(x+Q(1,2)) if x>=0 else -int(-x+Q(1,2))


def stable(n,p,c,error,query):
    """The caller supplies a valid curve with adversarial error at most error."""
    validate(n,p,c)
    if type(error) not in (int,Q) or error<0:
        raise ValueError('Invalid tolerance')
    if not n or not p:
        return lambda t:Q(0)
    if 2*error>=distance(n,p,c):
        raise ValueError('No uniform guarantee')
    y = []
    for t in range(p+1):
        v = query(t)
        j = nearest(v)
        if abs(j-v)>error or not 0<=j<=c:
            raise ValueError('Invalid integer sample')
        y.append(j)
    if y[-1]!=0:
        raise ValueError('Positive response at maximum pressure')
    m = next(i for i,a in enumerate(y) if a<c)
    if m:
        d = y[m]
        slack = c-d
        h = d-y[m+1] if m<p else 0
        lower = max(h,slack)
        if lower>n:
            raise ValueError('Impossible boundary')
        k = n
        if lower<n:
            u = Q(slack,n)
            v = query(m-u)
            if type(v) not in (int,Q):
                raise ValueError('Use exact rational readings')
            k = nearest((v-d)/u)
            if not lower<=k<=n or abs(d+u*k-v)>error:
                raise ValueError('Invalid slope')
    def evaluate(t):
        if type(t) not in (int,Q) or not 0<=t<=p:
            raise ValueError('Threshold outside query domain')
        if t==p:
            return Q(0)
        if t<m:
            return min(c,y[m]+k*(m-t))
        j = int(t)
        return y[j]+(t-j)*(y[j+1]-y[j])
    return evaluate


def whole(n,p,c,query,grid=None):
    """Nearest-integer responses. Thresholds can be exact rational numbers."""
    validate(n,p,c)
    if not n or not p:
        return lambda t:Q(0)
    probe = (lambda j:Q(1,2*j+1)) if grid is None else grid_probe(n,grid)
    return _read(n,p,c,query,probe)


def _read(n,p,c,query,probe):
    def ask(t):
        y = query(t)
        if type(y)!=int or not 0<=y<=c:
            raise ValueError('Expected a whole reading in range')
        return y
    y = [ask(j) for j in range(p+1)]
    if y[-1]:
        raise ValueError('Invalid final reading')
    m = next(i for i,v in enumerate(y) if v<c)
    if m:
        d = y[m]
        h = d-y[m+1] if m<p else 0
        lo,hi = max(h,c-d),n
        if lo>hi:
            raise ValueError('Impossible boundary')
        while lo<hi:
            j = (lo+hi)//2
            # The chosen probe separates slopes through j from larger ones.
            if ask(m-probe(j))>d:
                lo = j+1
            else:
                hi = j
        k = lo
    def evaluate(t):
        if type(t) not in (int,Q) or not 0<=t<=p:
            raise ValueError('Threshold outside range')
        if t==p:
            return Q(0)
        if t<m:
            return min(c,y[m]+k*(m-t))
        j = int(t)
        return y[j]+(t-j)*(y[j+1]-y[j])
    return evaluate


def least_grid(n):
    """Smallest uniform subdivision count for whole readings, half upward."""
    from math import isqrt
    if type(n)!=int or n<1:
        raise ValueError('Positive window size required')
    last = n+1-isqrt(4*n-1)
    return 2*((last+n-1)**2//4)+1


def switches(n,q):
    if any(type(v)!=int or v<=0 for v in (n,q)):
        raise ValueError('Positive grid and window required')
    return tuple(1+(q-1)//(2*k) for k in range(1,n+1))


def grid_probe(n,q):
    cuts = switches(n,q)
    if len(set(cuts))!=n:
        raise ValueError('Grid cannot separate all slopes')
    return lambda j:Q(cuts[j],q)


def robust_probes(n,placement,readout,grid=None):
    """Worst-case half-up rounding. Distances are measured back from m."""
    from math import ceil
    if type(n)!=int or n<2:
        raise ValueError('At least two ticks required')
    if any(type(v) not in (int,Q) or v<0 for v in (placement,readout)):
        raise ValueError('Nonnegative rational bounds required')
    if grid is not None and (type(grid)!=int or grid<=0):
        raise ValueError('Positive integer grid required')
    result = []
    for j in range(1,n):
        low = (Q(1,2)+readout)/(j+1)+placement
        high = (Q(1,2)-readout)/j-placement
        u = (low+high)/2 if grid is None else Q(ceil(grid*low),grid)
        if not low<=u<high:
            raise ValueError('No guaranteed separation')
        result.append(u)
    return tuple(result)


def robust(n,p,c,query,placement,readout,grid=None):
    """Recover the curve despite bounded threshold and pre-rounding errors."""
    validate(n,p,c)
    probes = robust_probes(n,placement,readout,grid)
    return _read(n,p,c,query,lambda j:probes[j-1])
