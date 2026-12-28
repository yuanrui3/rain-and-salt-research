"""A random clock offset is missing. The decoder only sees an integer bin."""
from fractions import Fraction as F
from math import isqrt
from pulse_offset import summary


def risk(k,b):
    # Displacement is in 1/(2K) clock spacings.
    assert b>=2*k
    residues = [(j*b)%(2*k) for j in range(1,2*k,2)]
    excess = sum((r-k)**2 for r in residues)
    return F(351,4*k)+F(351*k,12*b*b)+F(351*excess,4*k*k*b*b)


def integrate(k,b):
    # Units 1/(KB). Weight of seeing label i given t is a clipped
    # triangle of height 1 centered at (i+1)K. Integrate the product
    # of two affine functions by exact endpoint quadrature.
    scale = k*b
    best = control = 0
    def votes(a,z,i):
        def point(t):
            height = max(0,k-abs(t-(i+1)*k))
            warm = min(b,max(0,z-t))
            return height,warm
        lo = max(0,i*k)
        hi = min(scale,(i+2)*k)
        knots = sorted({lo,hi}|{t for t in (a,z,(i+1)*k) if lo<t<hi})
        all_mass = reset = 0
        for l,h in zip(knots,knots[1:]):
            x,u = point(l)
            y,v = point(h)
            reset += (h-l)*(x*(2*u+v)+y*(u+2*v))
            all_mass += 3*b*(h-l)*(x+y)
        assert 0<=reset<=all_mass
        return reset,all_mass-reset

    for j in range(k):
        a,z = j*b,(j+1)*b
        aligned = (a+z+k-1)//(2*k)
        # Include all labels that overlap the cell or can be wrong
        # under the control. Others fall wholly on the predicted side.
        for i in range(max(-1,a//k-1),min(b,(z+k-1)//k)):
            warm,cold = votes(a,z,i)
            best += min(warm,cold)
            control += cold if i<aligned else warm
        assert a//k-1<aligned<=(z+k-1)//k
    for i in (-1,b-1):
        assert sum(votes(0,b,i))==3*b*k*k
    return tuple(F(351*v,6*k*scale*scale) for v in (best,control))


def main():
    for k in range(1,9):
        for b in range(2*k,33):
            best,control = integrate(k,b)
            assert summary(k,b)[2]<=best==risk(k,b)<=control
    k = 88
    limit = isqrt(468*k*k-1)+1
    values = {}
    for b in range(2*k,limit+1):
        known = summary(k,b)
        best,control = integrate(k,b)
        assert known[2]<=best==risk(k,b)<=control
        values[b] = known[2],known[3],best,control
    first = min(b for b,v in values.items() if v[2]<=1)
    last = max(b for b,v in values.items() if v[2]>1)
    assert last<limit
    print('bound first last permanent',limit,first,last,last+1)
    print('known only passes',sum(u<=1<h for u,w,h,c in values.values()))
    print('control ties strict losses',sum(h==c for u,w,h,c in values.values()),
          sum(h<c for u,w,h,c in values.values()))
    print('B known_uniform worst_known hidden control')
    for b in sorted({176,256,951,952,953,1496,1497,1584,1585,first,last,last+1}):
        print(b,*values[b])


if __name__=='__main__':
    main()
