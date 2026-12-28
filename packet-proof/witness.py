"""One fixed common-origin packet collision, in exact decimal-rational arithmetic."""
from fractions import Fraction as Q

SHORT = Q(2, 15)  # hours
OFFSET = Q('0.004116')


def smooth(u):
    u = max(Q(0), min(u, Q(1)))
    return u*u*(3-2*u)


def rates(air, water, cloud, wind, rain):
    # All four events are dark. Offshore .05 and fetch .9 are fixed.
    flow = wind*(1-Q('.88')*Q('.1')*Q('.95'))
    liquid = rain*smooth((air+1)/2)
    transfer = 11+Q('.34')*flow+Q('1.16')*liquid
    mix = Q('.57')+Q('2.15')*Q('.05')+Q('.34')*flow+Q('.9')*liquid
    radiation = -20*(1-Q('.84')*cloud)
    capacity = Q(4186,306)*(Q('.025')+Q('.255')*Q('.05')**2)
    return (radiation+transfer*air+mix*water)/85, (transfer+mix)/(85*capacity)


def common():
    a,b = rates(Q('-2.95'),Q('1.1'),Q('.01'),15,0)
    d = Q('.65')*smooth(Q(59,60))+Q('.04')
    return -a,b,d,Q('.23')


def liquid(air, rain):
    a,b = rates(Q(air),2,Q('.5'),1,Q(rain))
    rho = (1+b/360)**-48
    assert 0 < rho < 1
    return rho, (1-rho)*a/b


def source():
    # y = rho * h + intercept for each of P, W, D.
    A,a = liquid('1','.1')
    B,b = liquid('1.5','.5')
    C,c = liquid('-3','0')
    wet = common()[0]*SHORT+OFFSET
    start = (((wet-c)/C-b)/B-a)/A
    p = A*start+a
    pw,pd = B*p+b,C*p+c
    assert 0 < start < 3 and min(p,pw,pd,C*pw+c,B*pd+b)>0
    assert C*pw+c == wet
    return start,(wet,B*pd+b)


def packet(depth,rime):
    assert 0<=depth<=10 and 0<=rime<=1
    raw = smooth(depth*Q(4,5)),depth/10,Q('.85')*rime*smooth(depth*Q(5,8))
    return tuple((255*v+Q(1,2))//1 for v in raw)


def visits(h,early):
    # In this band the first short step stays liquid and the first long freezes.
    c,b,d,k = common()
    X = c*SHORT
    u = k*SHORT
    assert X<h<2*X and 0<2*u<1
    if early:
        first = (Q(0),Q(0))
        depth = 2*X-(h-X)/(1+b*SHORT)
        rime = d*(2*u)
    else:
        first = (2*X-h,d*(2*u))
        depth = 3*X-h
        rime = d*(1-(1-2*u)*(1-u))
    states = first,(depth,rime),(depth+X,rime+u*(d-rime))
    return tuple(packet(*v) for v in states)


def contrast_bounds(rows):
    # Rows are wet early, wet late, dry early, dry late. Group equal frost.
    assert len(rows)==4
    groups = {}
    for sign,(C,_,F) in zip((1,-1,-1,1),rows):
        mask = smooth(Q(10*C-102,2295))
        groups[F] = groups.get(F,Q(0))+sign*mask*Q(F,255)
    return tuple(sum(w*(Q('.66') if (w>0)==upper else Q('.18'))
                     for w in groups.values()) for upper in (False,True))


def witness():
    origin,entries = source()
    paths = [visits(h,early) for h in entries for early in (True,False)]
    first,before,after = tuple(zip(*paths))
    assert before[0]==before[1] and before[2]==before[3]
    assert all(F==0 for _,_,F in before)
    assert after==((33,7,1),(32,7,1),(32,7,1),(31,7,1))
    lo,hi = contrast_bounds(after)
    assert 0<lo<=hi
    return first,before,after


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    visits_by_time = witness()
    for label,rows in zip(('first preview','minute 24','minute 32'),visits_by_time):
        print(label,*rows)
    lo,hi = contrast_bounds(visits_by_time[2])
    print('early minus late',float(lo),float(hi))
    print('paper drift (late minus early)',float(-hi),float(-lo))
    print('packet-only worst absolute error at least',float(lo/2))
