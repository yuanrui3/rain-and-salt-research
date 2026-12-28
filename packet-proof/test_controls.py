"""Independent packet certificates using rational bounds, no sampled trajectories."""
from decimal import localcontext
from fractions import Fraction as F
from importlib.util import spec_from_file_location,module_from_spec
from pathlib import Path

spec = spec_from_file_location('controls',Path(__file__).with_name('controls.py'))
ctrl = module_from_spec(spec)
spec.loader.exec_module(ctrl)
w = ctrl.w


def check_codes(depth,rime,expected):
    assert 0 < depth < 1 and 0 < rime < 1
    raw = (F(816,25)*depth**2*(15-8*depth),F(51,2)*depth,
           F(867,4)*rime*depth**2*(F(75,64)-F(125,256)*depth))
    for v,n in zip(raw,expected):
        assert abs(v-n) < F(1,2)


def alternating(t,exp):
    # Odd and even partial sums enclose log(1+t) and 1-exp(-t).
    assert 0<t<1
    term = t
    total = t
    for j in range(2,13):
        term *= -t*(1 if exp else j-1)/j
        total += term
    assert term<0
    return total,total-term


def bracket(value):
    # Outward rounding before nested series prevents giant denominators.
    scale = 10**18
    n = (value*scale)//1
    assert F(n,scale)<=value<F(n+1,scale)
    return F(n,scale), F(n+1,scale)


def check_source():
    # Expand the input and damping numerators independently. The prefix
    # radiation is -11.6 and effective wind is .9164. The factor 360
    # converts a ten-second step to hours.
    def terms(heat,loss):
        a = F(heat)/85
        b = F(loss)*F('3.6')/(4186*F('.0256375'))
        r = (360/(360+b))**48
        return r, a*(1-r)/b
    A,a = terms('1.985728','12.506652')
    B,p = terms('9.115516','13.330652')
    C,q = terms('-43.556576','12.300652')
    start,entries = w.source()
    assert F('.17685120119307423')<start<F('.17685120119307425')
    common = (A*start+a)*B*C
    assert entries==(common+C*p+q,common+B*q+p)
    # Both schedules use the same two events. Only the duration order changes.
    c,b,d,k = w.common()
    X,u = 2*c/15,2*k/15
    low,high = F(153537133375,549755813888),F(2456594134005,8796093022208)
    def boundary(z):
        return 8160*z*z*(15-8*z)-8125
    assert 0<low<high<F(5,4) and boundary(low)<0<boundary(high)
    for z in (low,high):
        offset = (3*X-z)*(1+b/15)
        assert (offset*10**6+F(1,2))//1==4116
    assert entries[0]==X+F('.004116')
    for h in entries:
        early = (h-X)/(1+2*b/15)
        late = h-2*X
        assert early>0>late
        for short_first,depth,remaining in (
                (True, 2*X-early, 1-2*u),
                (False, X-late, (1-u)*(1-2*u))):
            first,previous,terminal = w.visits(h,short_first)
            if short_first:
                assert first==(0,0,0)
            else:
                check_codes(-late,2*d*u,first)
            check_codes(depth,d*(1-remaining),previous)
            check_codes(depth+X,d*(1-remaining*(1-u)),terminal)
    print('common origin, liquid entry and three readouts verified')


def certify():
    c,b,d,k = F(7522873,10625000),F(10812744,15331225),F(1489243,2160000),F(23,100)
    assert w.common()==(c,b,d,k)
    starts = w.source()[1]
    for j,h in enumerate(starts):
        expected = ((16-j,5,0),(33,7,1))
        # Direct liquid crossing brackets. Check the last liquid step
        # using the exact power inequality, independent of the log formula.
        for dt,indices in [(10,(47,49)),(2,(238,249))]:
            n=indices[j]
            t=F(dt,3600)
            ratio=1+b*t
            assert ratio**n < 1+h*b/c < ratio**(n+1)
            heat=(h-c*(ratio**n-1)/b)/ratio**n
            assert 0<heat<c*t
            for minutes,goal in zip((24,32),expected):
                count=minutes*60//dt-n
                check_codes(count*t*c-heat,d*(1-(1-k*t)**count),goal)
            stamp,actual=ctrl.fixed(h,dt)
            assert actual==expected and stamp==(n+1)*dt
        low,high=bracket(h*b/c)
        bounds=alternating(low,False)[0],alternating(high,False)[1]
        stamp,actual=ctrl.fixed(h,0)
        assert actual==expected and bounds[0]<F(stamp)*b/3600<bounds[1]
        # Both raw channels are monotone in depth and rime. Test corners.
        for minutes,goal in zip((24,32),expected):
            for delay in bounds:
                age=F(minutes,60)-delay/b
                depth=bracket(c*age)
                low,high=bracket(k*age)
                rates=alternating(low,True)[0],alternating(high,True)[1]
                for z,rate in zip(depth,rates):
                    check_codes(z,d*rate,goal)
    print('certified 12 fixed-target packets with rational enclosures')


def verify_information():
    first,before,after=w.witness()
    assert first==((0,0,0),(4,2,0),(0,0,0),(3,2,0))
    assert before==((15,5,0),(15,5,0),(14,5,0),(14,5,0))
    queries=ctrl.identify()
    assert {s for s,count in queries.items() if count==1}=={
        'both packets','elapsed, total, last, count, sorted prefix',
        'common entries and coefficients','earlier frost'}
    assert len(queries)==10
    X=w.common()[0]*w.SHORT
    for h in w.source()[1]:
        assert 0<h-X<X
        assert 2*X-(h-X)/(1+w.common()[1]*w.SHORT)>3*X-h
    # Explicitly keep registration fixed. No pooling across material outputs.
    def env(code):
        q=(F(code)-F('10.2'))/F('229.5')
        return (3*q*q-2*q**3)/255
    a,b,c=map(env,(33,32,31))
    assert a-b>b-c>0
    for i,gap in enumerate((a-b,b-c)):
        fixed=(33,7,1)
        assert w.contrast_bounds((after[i],fixed,after[2+i],fixed))==(
            F('.18')*gap,F('.66')*gap)
    assert w.contrast_bounds(after)==(F('.18')*(a-2*b+c),F('.66')*(a-2*b+c))
    print('10 schedule queries, two error signs and paired change verified')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    with localcontext() as ctx:
        ctx.prec=60
        check_source()
        certify()
        verify_information()
