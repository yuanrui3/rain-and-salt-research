"""Analytic signal coefficient compared to finite derivatives of the complete response."""
from decimal import Decimal as D,localcontext
from pathlib import Path
from ring_gain import finite,gram


def coefficient(r):
    p = 2/r**2-2
    rate = -4/r**3
    logh = (D(9)/10).ln()/2
    w = (p*logh).exp()/2
    beam,side = D('.8'),D('.6')
    c0 = beam*(D('.3')+w)
    c1 = side*(D('.3')+w)+beam*w*p/3
    term = side*p/3+beam*p*(p-1)/18
    c2 = w*term
    d0 = beam*logh*w
    d1 = side*logh*w+beam*w*(1+p*logh)/3
    d2 = w*(logh*term+side/3+beam*(2*p-1)/18)
    return rate*(d2+c2*(d0/c0-2*d1/c1))


def check():
    table = Path(__file__).with_name('ring-gain.txt').read_text().splitlines()[2:]
    published = {(D(r),label):D(val) for r,label,length,_,val,_ in map(str.split,table)
                 if label!='diagonal' and length=='0.001'}
    assert len(published)==6
    print('roughness signed-coefficient max-relative-errors lengths 1e-3 1e-4 1e-5')
    for r in map(D,('.2','.4','.8')):
        value = coefficient(r)
        assert value
        worst = []
        for k in (3,4,5):
            size = D(1).scaleb(-k)
            errors = []
            for label,a,b in [('axis',1,0),('oblique',4,3),('near',21,20),('diagonal',1,1)]:
                norm = D(a*a+b*b).sqrt()
                x,y = size*a/norm,size*b/norm
                observed = gram(finite(x,y,r),(0,1,3),4)
                predicted = abs(value*(x*x-y*y))
                if a==b:
                    assert predicted==0 and observed<D('1e-30')
                    continue
                errors.append(abs(observed/predicted-1))
                if k==3 and label in ('axis','oblique'):
                    assert abs(observed/published[r,label]-1)<D('1e-8')
            worst.append(max(errors))
        print(r,'%.10g'%float(value),*('%.5e'%float(x) for x in worst))
        assert worst[-1]<D('1e-5')


if __name__=='__main__':
    with localcontext() as ctx:
        ctx.prec = 65
        check()
