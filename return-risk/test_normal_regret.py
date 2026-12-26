from math import cos,dist,fsum,hypot,pi,sin
from itertools import product
from cap_mean import orientation


def loss(p,w):
    return p*dist(u,w)**2+(1-p)*dist(v,w)**2


cases = 0
u = (1.,0.,0.)
for theta in (.0001,.03,.7,pi/2,2.4,pi-.02):
    v = (cos(theta),sin(theta),0.)
    c = cos(theta/2)
    d = dist(u,v)
    radius = 2*sin(theta/4)
    for cap in (radius,.5*(radius+d),d,2.):
        ps = [k/16 for k in range(17)]
        ws = {p:orientation(u,v,p,cap) for p in ps}
        for p,q in product(ps,repeat=2):
            delta = loss(p,ws[q])-loss(p,ws[p])
            bound = (p-q)**2*d*d/c
            assert -1e-13<=delta<=min(bound,2*cap*cap*abs(p-q))+1e-13
            z = tuple(x-y for x,y in zip(ws[p],ws[q]))
            mq = tuple(q*x+(1-q)*y for x,y in zip(u,v))
            assert fsum(x*y for x,y in zip(mq,z))<=-c*hypot(*z)**2/2+1e-13
            cases += 1
    for step in (1e-3,1e-6,1e-9):
        x = (step*d)**2
        ratio = 2/(hypot(c,step*d)+c)
        assert ratio<=1/c+1e-12 and abs(ratio*c-1)<=x/(4*c*c)+1e-14
    assert abs(ratio*c-1)<1e-12
print('PASS',cases,'spherical regret and tangent checks plus the sharp limit')
