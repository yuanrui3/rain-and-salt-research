"""Conservative fixed-size decisions from paired registration rectangles."""
from fractions import Fraction as F
from calibrate import HERE,controls
from cells import envelopes

SIZES = (32,64,128,256,512)


def endpoints():
    key,event,l,h = (HERE/'results.txt').read_text().splitlines()[1].split()
    assert (key,event)==('iid','neural')
    return F(l)-F(1,10),F(h)+F(1,10)


def closed(fields,n):
    # Negate the neural minus table fields. A strict win needs all positive.
    def value(f,i,j):
        s = 1 if i>=0 else -1
        t = 1 if j>=0 else -1
        u,v = abs(i),abs(j)
        return -((n-u)*((n-v)*f[0,0]+v*f[0,t])+u*((n-v)*f[s,0]+v*f[s,t]))
    def line(i):
        return [tuple(value(f,i,j) for f in fields) for j in range(-n,n+1)]
    prev = line(-n)
    out = []
    for i in range(1-n,n+1):
        nxt = line(i)
        row = []
        for j in range(2*n):
            box = (prev[j],prev[j+1],nxt[j],nxt[j+1])
            row.append((all(min(c)>0 for c in box),all(max(c)>0 for c in zip(*box))))
        out.append(row)
        prev = nxt
    return out


def cumulative(n,p):
    a,b = p.numerator,p.denominator-p.numerator
    mass = b**n
    total = mass
    yield total
    for k in range(n):
        mass,mod = divmod(mass*a*(n-k),b*(k+1))
        assert mod==0
        total += mass
        yield total
    assert total==p.denominator**n


def lower(n,p):
    return max((i for i,v in enumerate(cumulative(n,p)) if 40*v<=p.denominator**n),default=-1)


def limits(n):
    if type(n) is not int or n not in SIZES:
        raise ValueError('choose one planned sample size')
    l,h = endpoints()
    return lower(n,l),n-lower(n,1-h)


def decide(grid,draws):
    low,high = limits(len(draws))
    d = u = 0
    for i,j in draws:
        if any(type(k) is not int or not 0<=k<256 for k in (i,j)):
            raise ValueError('invalid bin')
        certain,possible = grid[i][j]
        d += certain
        u += possible
    return 'below' if u<=low else 'above' if d>=high else 'unresolved'


def power(n,k,p):
    if k<0:
        return F(0)
    return F(list(cumulative(n,p))[k],p.denominator**n)


def report(check=None):
    fields,_,_ = controls()
    cert = closed(fields,128)
    interior = envelopes(fields,128,-1)
    for k in (0,1):
        count = sum(x[k] for row in cert for x in row)
        changes = sum(cert[i][j][k]!=v for i,row in enumerate(interior[k]) for j,v in enumerate(row))
        print(('definite','possible')[k],count,'changed',changes)
    if check:
        check(fields,cert)
    for n in SIZES:
        l,h = limits(n)
        a = power(n,l,F(3,25))
        b = power(n,n-h,F(14,25))
        print(n,l,h,format(float(a),'.8f'),format(float(b),'.8f'))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    report()
