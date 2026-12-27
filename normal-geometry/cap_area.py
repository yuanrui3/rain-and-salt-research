"""Solid-angle fraction of a positive quadratic island inside a 45-degree cap."""
from fractions import Fraction as F
from math import factorial as fac, isqrt
from pathlib import Path


def roots(q):
    assert q>=0
    scale = 10**28
    k = isqrt((q*scale*scale).__floor__())
    assert F(k,scale)**2<=q<F(k+1,scale)**2
    return F(k,scale),F(k+1,scale)


def ellipse(form):
    # f + 2 dx + 2 ey - A xx - 2 B xy - C yy
    a,b,c,d,e,f = map(F,form)
    A,B,C = -a,-b,-c
    det = A*C-B*B
    if A<=0 or det<=0:
        raise ValueError("not strictly concave")
    x,y = (C*d-B*e)/det,(A*e-B*d)/det
    h = f+d*x+e*y
    if h<=0:
        raise ValueError("empty positive island")
    # x+u, y+m*u+v with u²/U + v²/V < 1
    m,U,V = -B/C,h*C/det,h/C
    # Support in each coordinate, bounding the entire enclosing rectangle.
    bound = (abs(x)+roots(U)[1])**2+(abs(y)+roots(V+m*m*U)[1])**2
    if bound>=F(1,2):
        raise ValueError("outside series safeguard")
    return x,y,m,U,V


def moment(i,j,U,V):
    if i%2 or j%2:
        return F(0)
    p,q = i//2,j//2
    return F(fac(i)*fac(j),4**(p+q)*fac(p)*fac(q)*fac(p+q+1))*U**p*V**q


def fraction(form,terms=8):
    if type(terms)!=int or terms<2 or terms%2:
        raise ValueError("even degree required")
    x,y,m,U,V = ellipse(form)
    radius = {(0,0):x*x+y*y,(1,0):2*(x+m*y),(0,1):2*y,
              (2,0):1+m*m,(0,2):F(1),(1,1):2*m}
    poly = {(0,0):F(1)}
    acc,coef = F(1),F(1)
    for k in range(1,terms+1):
        nxt = {}
        for (i,j),w in poly.items():
            for (p,q),s in radius.items():
                key = (i+p,j+q)
                nxt[key] = nxt.get(key,F(0))+w*s
        poly = nxt
        coef *= F(-2*k-1,2*k)
        old = acc
        acc += coef*sum(w*moment(i,j,U,V) for (i,j),w in poly.items())
    lo,hi = roots(U*V)
    left,right = roots(F(2))
    assert 0<old<acc
    return old*lo/(2-left),acc*hi/(2-right)


def bracket(form):
    margin = F(224,2**80)
    *rest,f = form
    lower = fraction((*rest,f-margin))[0]
    upper = fraction((*rest,f+margin))[1]
    assert 0<lower<upper<1
    return lower,upper


def mixed():
    rows = Path(__file__).with_name('fixed.txt').read_text().splitlines()
    label = 'case continuous omit30 163 -1'
    assert rows.count(label)==1
    part = rows[rows.index(label)+1:]
    end = part.index('decision mixed opposes_mean yes')
    matrices = [r.split() for r in part[:end] if r.startswith('matrix ')]
    assert [r[1] for r in matrices]==['0','1'] and all(len(r)==8 for r in matrices)
    return [tuple(map(F,r[2:])) for r in matrices]


if __name__=='__main__':
    for i,form in enumerate(mixed()):
        print(i,*(f'{float(v)*100:.12f}%' for v in bracket(form)))
