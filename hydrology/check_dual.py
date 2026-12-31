"""Verify two optimal linear readouts using rational intervals only."""
from fractions import Fraction as F
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_noise import exponential
from check_memory import mul, sub


def response(h,p):
    def integral(tau):
        v,e=exponential(list(map(F,p)),F(h,tau))
        return h*(v-e),h*(v+e)
    x=integral(48)
    g=mul(sub(integral(840),x),(F(35,33),)*2)
    total=h*sum(F(v,i+1) for i,v in enumerate(p))
    return x,g,sub(sub((total,total),x),g)


def div(x,y):
    assert y[0]>0
    return mul(x,(1/y[1],1/y[0]))


def determinant(a,b,c,d):
    return sub(mul(a,d),mul(b,c))


def check():
    assert __debug__
    m=response(12,(0,1,3,2))
    d=response(24,(0,2,-12,16))
    a=response(12,(0,1,2))
    z=response(24,(1,-6,8))
    den=determinant(a[0],a[1],m[0],m[1])
    alpha=div(sub(a[0],a[1]),den)
    beta=div(sub(m[0],m[1]),den)
    assert beta[0]>0
    free=sub(mul(alpha,m[2]),mul(beta,a[2]))
    assert 0 < free[0] <= free[1] < F(1,100)
    print('dual third',*map(float,free))
    for i,label in ((1,'0.94261806'),(2,'0.02532189')):
        x=div(determinant(z[i],a[1],d[i],m[1]),den)
        y=div(determinant(a[0],z[i],m[0],d[i]),den)
        assert x[0]>0 and y[0]>0
        assert F(label)-F(1,200000000)<x[0]+y[0]<=x[1]+y[1]<F(label)+F(1,200000000)
        assert label in Path(__file__).with_name('Dual.md').read_text()
        assert mul(div(d[i],m[0]),a[0])[0]>z[i][1]
        for p,q in [((1,3,2),(0,-2,8)),((0,-4,-4),(0,8,-16))]:
            morning=response(12,p)
            direct=sub(sub(response(24,q)[i],mul(x,morning[0])),mul(y,morning[1]))
            assert direct[0]>0
            print('positive direct hours',*map(float,direct))
        print('gain',float(x[0]+y[0]),float(x[1]+y[1]))


if __name__=='__main__':
    check()
