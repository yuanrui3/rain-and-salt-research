"""Independent half-angle ratios for three equal-size rings. Python Decimal only."""
from decimal import Decimal as D,localcontext
assert __debug__
def atan_inv(k):
    v=D(1)/k
    return sum((-1)**j*v**(2*j+1)/(2*j+1) for j in range(96))
def cosine(x):
    term=s=D(1)
    for i in range(1,40):
        term*=-x*x/((2*i-1)*(2*i))
        s+=term
    return s
def norm(u):return sum(a*a for a in u).sqrt()
def calc(p,d,prec):
    with localcontext() as ctx:
        ctx.prec=prec
        rad=(16*atan_inv(5)-4*atan_inv(239))/180
        angles=[(37+k*d)*rad for k in (-1,0,1)]
        a=[cosine(z) for z in angles]
        t=[cosine(z/2)**p for z in angles]
        b=[x*y for x,y in zip(a,t)]
        h=[x*y.ln()/2 for x,y in zip(b,t)]
        v=[a[j-2]*b[j-1]-a[j-1]*b[j-2] for j in range(3)]
        ratio=abs(sum(x*y for x,y in zip(v,h)))/(norm(v)*norm(h))
        tan2=(1-a[1])/(1+a[1])
        expected=(p*d*rad)**2*tan2/(4*D(18).sqrt()*abs(t[1].ln()))
        return ratio,abs(ratio/expected-1)
saved={4:('1.51494072e-8','1.51493844e-6','0.000151470783','0.0149303092'),
       16:('6.05976326e-8','6.05978024e-6','0.000606147717','0.0620957304'),
       64:('2.42390101e-7','2.42348336e-5','0.00238242188','0.0848546407')}
for p,values in saved.items():
    for j in range(-4,2):
        d=D(10)**j
        low=calc(p,d,60)
        r,e=calc(p,d,90)
        assert max(abs(low[0]-r),abs(low[1]-e))<D('1e-32')
        delta=abs(D(values[j+2])/r-1) if j>=-2 else None
        print(p,d,'relative deviations',float(e),None if delta is None else float(delta))
