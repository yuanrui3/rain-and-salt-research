"""Scalar reconstruction of all 480 reference readings for the one-edit example."""
from math import cos,exp,floor,hypot,pi,sin,sqrt,tanh
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
WAVES = [(3.1,1.7,.44),(-1.9,5.7,-.32),(7.9,-2.3,.18),(6.4,8.2,.26)]
PHASE = np.random.default_rng(1).uniform(0,2*pi,4)


def brightness(u,v,f):
    height = dx = dy = 0
    waves = []
    for (a,b,c),phase in zip(WAVES,PHASE):
        angle = 2*pi*(a*u+b*v)+phase
        waves.append(angle)
        height += c*cos(angle)
        scale = c*sin(angle)/hypot(a,b)
        dx += scale*a
        dy += scale*b
    ridge = tanh(3.2*height+.9*(2*f-1))
    factor = .65+.73*(1-ridge*ridge)
    rough = .68*ridge+.22*cos(waves[2])*sin(waves[0])
    assert max(abs(factor*dx),abs(factor*dy),abs(rough))<1.5
    k = .14*f*factor
    x,y = k*dx,k*dy
    z = 1/hypot(x,y,1)
    r = .09+.42*f+.16*f*rough
    assert .04<r<1
    for a in (x,-x,y,-y,None):
        incident = z if a is None else z*(3*a+4)/5
        half = z if a is None else z*(a+3)/sqrt(10)
        assert 0<incident<=1 and 0<half<=1
        yield 255*incident*(.3+.5*half**(2/r**2-2))


def panel(ab,parts):
    cool = lambda x: .9+(x-.9)*exp(-.23)
    dry = lambda x: x*exp(-.87)
    r = dry(cool(.25)) if ab else cool(dry(.25))
    r *= (1-11/(30*parts))**parts if parts else exp(-11/30)
    f = .85*r*exp(-11/600)
    return [v for i in range(4) for j in range(4)
            for v in brightness((2*i+1)/8,(2*j+1)/8,f)]


def check():
    raw = [panel(ab,p) for ab in (True,False) for p in (1,4,0)]
    assert min(abs(v%1-.5) for row in raw for v in row)>1e-9
    rounded = [[floor(v+.5) for v in row] for row in raw]
    actual = rounded[1].copy()
    def scores():
        return [max(abs(a-b) for a,b in zip(actual,row)) for row in rounded]
    before = scores()
    k = 5*5+4
    x = raw[1][k]
    assert actual[k]==204 and 200.5<.99*x<201.5
    actual[k] = floor(.99*x+.5)
    after = scores()
    assert before==[1,0,1,2,3,3] and after==[3,3,3,2,3,3]
    line = 'R R first vertical 1 0 1 5 204 201 '+' '.join(map(str,before+after))
    assert line in (HERE/'ring-sparse.txt').read_text().splitlines()
    assert all(any(floor(1.01*u+.5)<floor(.99*v+.5) or floor(1.01*v+.5)<floor(.99*u+.5)
                   for u,v in zip(raw[1],row)) for row in raw[3:])
    return x,.99*x


if __name__=='__main__':
    print('signal and low endpoint in code units',*check())
