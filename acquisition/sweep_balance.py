"""Rounding sensitivity of crossed acquisition weights from archived RMS values."""
from decimal import Decimal as D,localcontext
from pathlib import Path

HALF = D('0.5')
EPS = D('5e-13')


def archive():
    lines = Path(__file__).with_name('results.txt').read_text().splitlines()
    for name in ('reference','neural'):
        i, = [j for j,row in enumerate(lines) if row.startswith(name+' roughness ')]
        vals = []
        for label,row in zip(('oneF-fourR','oneR-fourF','cross-mean','forward','reverse'),
                             (lines[i+k] for k in (5,6,7,3,4)),strict=True):
            cells = row.split()
            assert cells[0]==label and cells[3]=='error' and len(cells[4].split('.')[1])==12
            vals.append(D(cells[4]))
        yield name,vals


def bounds(vals,eps=EPS):
    # Return center, low, high for summaries, allowing independent rounding.
    def bracket(sign):
        x,y,m,f,r = vals
        sq = lambda a,k:(a+k*eps)**2
        l = sq(y,sign)-sq(x,-sign)
        q = 2*(sq(x,-sign)+sq(y,-sign))-4*sq(m,sign)
        assert q>0 and l>0
        def limit(z):
            assert z>0
            return min(HALF,2*z/(high_l+(high_l*high_l+4*q*z).sqrt()))
        # Radius decreases with both coefficients. Bound the increase in
        # squared error separately from the allowed increase.
        high_l = sq(y,-sign)-sq(x,sign)
        high_q = 2*(sq(x,sign)+sq(y,sign))-4*sq(m,-sign)
        def at(delta):
            lin = high_l if delta>0 else l
            return (sq(m,sign)-delta*lin+delta**2*high_q).sqrt()
        assert l<q
        return (HALF+l/(2*q),(sq(m,sign)-high_l**2/(4*high_q)).sqrt(),
                limit(sq(min(f,r),sign)-sq(m,-sign)),limit(3*sq(m,sign)),
                at(-D('.05')),at(D('.05')))
    with localcontext() as ctx:
        ctx.prec = 50
        intervals = list(zip(*(bracket(i) for i in (0,-1,1))))
        assert all(a<=v<=b for v,a,b in intervals)
        return intervals


def report():
    for name,vals in archive():
        print(name)
        for key,(v,a,b) in zip(('optimum','minimum','same','double','w45','w55'),bounds(vals),strict=True):
            print(key,format(v,'.14f'),format(a,'.14f'),format(b,'.14f'))


if __name__=='__main__':
    report()
