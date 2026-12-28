"""Cross-check cleared polynomial against direct gates and geometric exceptions."""
from decimal import Decimal as D,localcontext
from fractions import Fraction as Q
import ridge_threshold as r

def check():
    t,p=r.coefficients()
    l,u=r.bracket(p)
    assert (l,u)==(Q(147473944581,137438953472),Q(73736972291,68719476736))
    assert u-l==Q(1,2**37)
    # Bound the derivative loss at the maximum permitted f, squaring to avoid sqrt.
    assert (2*Q(73,100)*Q(9,5)*Q(5,8))**2*Q(4,27)<Q(65,100)**2
    assert Q(5,7)*Q(138,100)<Q(3,2)
    with localcontext() as ctx:
        ctx.prec=65
        def dec(q):return D(q.numerator)/q.denominator
        T=D('.45').exp()
        assert dec(t[0])<T<dec(t[1])
        def checkq(q):
            q=dec(q)
            def envelope(f):
                z=q*(D('3.6')*f-D('1.8')).exp()
                return f*(D('.65')+D('2.92')*z/(1+z)**2)
            a,b,c=map(envelope,map(D,['.125','.625','.5']))
            diff=c-(b-a)
            nominal=diff*8/D('2.92')/q
            for z in (q,q*T,q/T**3):nominal*=(1+z)**2
            lo,hi=(sum(dec(v[i])*q**j for j,v in enumerate(p)) for i in (0,1))
            assert lo<nominal<hi
            def cosine(x,y):
                return (1+x*y/D(100))/((1+x*x/D(100))*(1+y*y/D(100))).sqrt()
            return diff,cosine(a,b)-cosine(0,c)
        assert checkq(l)[0]<0<checkq(u)[0]
        d,cosdiff=checkq(l-Q(1,10000))
        assert d<0<cosdiff
        assert checkq(Q(1,8))[1]<0 and checkq(Q(8))[1]>0
        for i in range(-6,7):checkq(Q(2)**i)
    print('PASS independent gate, derivative, bracketing and dot-product checks')

if __name__=='__main__':check()
