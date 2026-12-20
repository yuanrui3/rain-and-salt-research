"""Independent quadrature for piecewise bilinear fields and paired shift laws."""
from fractions import Fraction as Q
from itertools import product

from risk import NODES, SIGNS, describe, summary, unrestricted, verdict

FIRST = ('independent','opposite_magnitude','same_magnitude','same_signed','opposite_signed')


def tent(g,i,j,n):
    """n^2 times the interpolant at (i/n,j/n), with integral weights."""
    return sum(g[x,y]*max(0,n-abs(i-n*x))*max(0,n-abs(j-n*y)) for x,y in NODES)


def direct(g):
    # Four equal quadrants. Their midpoints integrate bilinear maps exactly.
    result = {'independent':Q(sum(tent(g,s,t,2) for s,t in SIGNS),16)}
    for law in FIRST[1:]:
        # On each half-diagonal the field is at most quadratic.
        value = 0
        for s,t in SIGNS:
            for k,w in enumerate((1,4,1)):
                y = {'opposite_magnitude':t*(2-k), 'same_magnitude':t*k,
                     'same_signed':s*k, 'opposite_signed':-s*k}[law]
                value += w*tent(g,s*k,y,2)
        result[law] = Q(value,4*6*4)
    if result!=summary(g):
        raise ArithmeticError('quadrature mismatch')
    return result


def rectangles(n,perm,fair):
    if type(n)!=int or n<1 or type(fair)!=bool:
        raise ValueError('bad partition')
    size = n if fair else 2*n
    if any(type(x)!=int for x in perm) or sorted(perm)!=list(range(size)):
        raise ValueError('invalid pairing')
    for i,j in enumerate(perm):
        if fair:
            for s,t in SIGNS:
                yield s*(2*i+1),t*(2*j+1)
        else:
            yield 2*i+1-size,2*j+1-size


def assigned(g,n,perm,fair):
    # Centres x,y are in units of 1/(2n). All cells lie inside a quadrant.
    m = 2*n
    value = count = 0
    sums = [0]*4
    for x,y in rectangles(n,perm,fair):
        center = tent(g,x,y,m)
        corners = sum(tent(g,(x+s)//2,(y+t)//2,n) for s,t in SIGNS)
        if center!=corners:
            raise ArithmeticError('cell integration mismatch')
        value += center
        count += 1
        for k,(u,v) in enumerate(product((x,2*abs(x)-m),(y,2*abs(y)-m))):
            sums[k] += u*v
    mu,coeff,_ = describe(g)
    result = Q(value,count*m*m)
    if result!=mu+sum(a*b for a,b in zip(sums,coeff))/(count*m*m):
        raise ArithmeticError('moment mismatch')
    if fair and any(sums[:3]):
        raise ArithmeticError('sign asymmetry')
    return result


def comparison(g,laws):
    values = direct(g)
    extremes = [values[name] for name in FIRST[1:3]]
    low,high = min(extremes),max(extremes)
    if not low<=values['independent']<=high:
        raise ArithmeticError('independence outside fair range')
    for name,(n,perm,fair) in laws.items():
        if name in values:
            raise ValueError('duplicate law')
        values[name] = assigned(g,n,perm,fair)
        if fair and not low<=values[name]<=high:
            raise ArithmeticError('fair law outside interval')
    return values,(low,high,verdict(extremes),describe(g)[2],unrestricted(g,values.values()))
