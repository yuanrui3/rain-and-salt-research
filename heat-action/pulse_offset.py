"""Replay bins with visible phase and an unchanged save."""
from fractions import Fraction as F
from math import gcd,lcm,isqrt
from pulse_fixed import fixed

H = F(1,2)


def wrap(x):
    return (x+H)%1-H


def evaluate(k,b,phase):
    n = k//gcd(k,b)
    center = n*(F(b,2*k)-phase)-F(n-1,2)
    variance = (F(n*n-1,12)+wrap(center)**2)/(n*n)
    return F(351,4*k)+F(351*k,b*b)*variance


def phases(k,b):
    n = k//gcd(k,b)
    best = (F(b,2*k)-F(n-1,2*n))%1
    return best,(best+F(1,2*n))%1


def summary(k,b):
    assert b>=k>=1
    best,worst = phases(k,b)
    mean = F(351,4*k)+F(351*k,12*b*b)
    low,high = evaluate(k,b,best),evaluate(k,b,worst)
    aligned = evaluate(k,b,F(0))
    assert low<=mean<=high and low<=aligned<=high
    return aligned,low,mean,high


def rectangles(k,b,phase):
    # Integer lattice. Disjoint q and t cells never incur a mistake.
    assert 0<=phase<=1
    scale = lcm(k,b*phase.denominator)
    w,step = scale//k,scale//b
    shift = int(step*phase)
    edges = [0]+[t for t in range(shift,scale,step) if t>0]+[scale]
    total = i = j = 0
    while i<k and j<len(edges)-1:
        q0,q1 = i*w,(i+1)*w
        a,z = edges[j],edges[j+1]
        # Integrate twice the cold area t > q in this rectangle.
        cold = (max(0,z-q0)**2-max(0,z-q1)**2
                -max(0,a-q0)**2+max(0,a-q1)**2)
        warm = 2*w*(z-a)-cold
        assert min(cold,warm)>=0
        total += min(cold,warm)
        i += q1<=z
        j += z<=q1
    assert i==k and j==len(edges)-1
    return F(351*total,2*scale*scale)


def direct(k,b):
    # Split at both cell edges and label-majority switches. Fit each
    # polynomial from direct rectangle areas and check an extra point.
    knots = sorted({F(1)}|{(F(b*i,2*k)-shift)%1
                           for i in range(2*k) for shift in (0,H)})
    def get(x):
        v = rectangles(k,b,x)
        assert v==evaluate(k,b,x)
        return v
    vals = []
    integral = F(0)
    for a,z in zip(knots,knots[1:]):
        u,v,w = get(a),get((a+z)/2),get(z)
        alpha = 2*(u+w-2*v)
        beta = w-u-alpha
        assert alpha>0 and get((3*a+z)/4)==u+beta/4+alpha/16
        vals.extend([u,w])
        vertex = -beta/(2*alpha)
        if 0<vertex<1:
            vals.append(get(a+(z-a)*vertex))
        integral += (z-a)*(u+4*v+w)/6
    assert (get(F(0)),min(vals),integral,max(vals))==summary(k,b)


def main():
    for k in range(1,9):
        for b in range(k,25):
            direct(k,b)
    k = 88
    limit = isqrt(351*k*k-1)+1
    rows = {b:summary(k,b) for b in range(k,limit+1)}
    for b,row in rows.items():
        assert row[0]==fixed(b,k)
    requested = {88,175,176,256,765,1496,1497}
    print('summary first last_failure permanent')
    for j,label in enumerate(('aligned','best','uniform','worst')):
        first = min(b for b,row in rows.items() if row[j]<=1)
        last = max((b for b,row in rows.items() if row[j]>1),default=k-1)
        assert last<limit
        print(label,first,last if last>=k else '-',last+1)
        requested.update(t for t in (first,last,last+1) if t>=k)
    print('spacing_denominator aligned best uniform worst best_phase worst_phase')
    for b in sorted(requested):
        u,v = phases(k,b)
        for t in (F(0),u,v,F(1,7)):
            assert evaluate(k,b,t)==rectangles(k,b,t)
        print(b,*rows[b],u,v)


if __name__=='__main__':
    main()
