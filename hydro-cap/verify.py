"""Numerical checks of reduced transfer identities, not an engine measurement."""
from math import exp,expm1,fsum,inf
from pathlib import Path
from hashlib import sha256

C = 59.4
R,S = exp(-1/48),exp(-1/840)
RHO = .95
CENTERS = tuple(C-2*i for i in range(1,25))
QUERIES = tuple(C-2*i-1 for i in range(25))
WEIGHTS = tuple((1-R)*R**i for i in range(23))+(R**23,)
LIMIT = RHO*WEIGHTS[-2]/2


def close(x,y):
    assert abs(x-y)<=1e-9,(x,y)


def ledger(start,inputs):
    # Soil is full storage in mm. Count overflow at the intake.
    soil = start+75.6
    ground = 65.
    runoff = release = 0.
    for p in inputs:
        intake = min(p,max(0.,135-soil),10.)
        runoff += p-intake
        soil += intake
        recharge = max(0.,soil-75.6)*(-expm1(-1/48))
        soil -= recharge
        ground += recharge
        out = ground*(-expm1(-1/840))
        ground -= out
        release += out
    return soil-75.6,ground,runoff,release


def compose(left,right):
    a,b,c = left
    d,e,f = right
    return d*a,d*b+e,min(d*c+e,f)


def summary(inputs):
    block = 1.,0.,inf
    for p in inputs:
        block = compose(block,(R,R*min(10.,p),R*C))
    return block


def envelope(start,inputs):
    # Unroll the upper envelopes without composing blocks.
    p = [min(x,10.) for x in inputs]
    n = len(p)
    raw = lambda j: fsum(R**(n-k)*p[k] for k in range(j,n))
    return min([R**n*start+raw(0)]+[R**(n-i)*C+raw(i+1) for i in range(n)])


def compare(start,inputs):
    x,g,u,q = start,65.,0.,0.
    for p in inputs:
        w = min(C,x+p,x+10.)
        u += p+x-w
        y = R*w
        incoming = g+w-y
        g = S*incoming
        q += incoming-g
        x = y
    result = ledger(start,inputs)
    for left,right in zip(result,(x,g,u,q)):
        close(left,right)
    close(sum(result),start+65+fsum(inputs))
    a,b,c = summary(inputs)
    close(result[0],min(a*start+b,c))
    close(result[0],envelope(start,inputs))
    return result


def rates(thresholds):
    return [C-thresholds[0]]+[C*(1-R)+R**i*(p-q)
          for i,(p,q) in enumerate(zip(thresholds,thresholds[1:]),1)]


def hinges(x,thresholds):
    assert len(thresholds)==24
    return fsum(w*max(0.,x-t) for w,t in zip(WEIGHTS,thresholds))


def test_transfer():
    for start in (0.,C-10,C-8,C):
        for inputs in ((),(0.,0.),(10.,0.),(13.,.25),(10.,5.),(5.,10.)):
            compare(start,inputs)
    first,second = (compare(C-8,input_) for input_ in ((10.,5.),(5.,10.)))
    d = 3*(1-R)
    for a,b,c in zip(first,second,(0.,S*S*d,-d,(1-S*S)*d)):
        close(a-b,c)
    assert abs(first[2]-second[2])>.06
    assert abs(compare(0.,(10.,5.))[0]-compare(0.,(5.,10.))[0])>.09
    knots = [C-i/4 for i in range(1,25)]
    rain = rates(knots)
    a,b,c = summary(rain[:5]),summary(rain[5:15]),summary(rain[15:])
    unit = summary([])
    assert compose(unit,a)==compose(a,unit)==a
    for t in (compose(a,compose(b,c)),compose(compose(a,b),c)):
        for x,y in zip(t,summary(rain)):
            close(x,y)
    slopes = []
    for hi,lo in zip([C]+knots,knots+[0.]):
        x,y = (2*lo+hi)/3,(lo+2*hi)/3
        rx,ry = (compare(v,rain)[2] for v in (x,y))
        close(rx,hinges(x,knots))
        close(ry,hinges(y,knots))
        slopes.append((ry-rx)/(y-x))
    for x,y in zip(slopes,[R**i for i in range(24)]+[0.]):
        close(x,y)
    recovered = []
    for i in range(24):
        t = (C if i==0 else knots[i-1])
        bottom = knots[i+1] if i+1<len(knots) else 0.
        x,y = (t+knots[i])/2,(bottom+knots[i])/2
        fx,fy = ledger(x,rain)[2],ledger(y,rain)[2]
        recovered.append((fy-slopes[i+1]*y-fx+slopes[i]*x)/(slopes[i]-slopes[i+1]))
    for x,y in zip(rates(recovered),rain):
        close(x,y)


def test_width():
    share = WEIGHTS[-2]/(2*WEIGHTS[-1])
    patterns = [[0.]*24,[RHO]*24,[-RHO]*24,[RHO,-RHO]*12]
    patterns += [[0.]*22+[v,-share*v] for v in (RHO,-RHO)]
    for j,v in enumerate(patterns):
        knots = [c+w for c,w in zip(CENTERS,v)]
        p = rates(knots)
        assert all(0<x<10 for x in p)
        m = knots[-1]+share*v[-2]
        decoded = knots[:-2]+[CENTERS[-2],m]
        grid = [0.,C,*QUERIES,*knots,*decoded]
        maximum = 0.
        for x in grid:
            value = compare(x,p)[2]
            close(value,hinges(x,knots))
            maximum = max(maximum,abs(hinges(x,decoded)-value))
        assert maximum<=LIMIT+1e-9
        if j>=4:
            close(m,CENTERS[-1])
            close(maximum,LIMIT)
            bad = knots[:-2]+[CENTERS[-2],knots[-1]]
            close(abs(hinges(C,bad)-hinges(C,knots)),2*LIMIT)
        values = [ledger(x,p)[2] for x in QUERIES]
        # For query interval i, knots at lower positions contribute their full slope.
        recovered = []
        for i,w in enumerate(WEIGHTS):
            diff = values[i]-values[i+1]
            tail = (QUERIES[i]-QUERIES[i+1])*fsum(WEIGHTS[i+1:])
            recovered.append(QUERIES[i]-(diff-tail)/w)
        for x,y in zip(rates(recovered),p):
            close(x,y)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    assert sha256(Path(__file__).with_name('Plan.md').read_bytes()).hexdigest()==(
        'c439d754a48a035f5df74b3881f8d6aeb6021cde8cb61d2ee9b79cac55ff83b8')
    test_transfer()
    test_width()
    print('PASS transfer, envelope, thresholds, inversion and width controls')
