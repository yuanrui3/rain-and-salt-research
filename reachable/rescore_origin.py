"""Independent high-precision rescore of the common-start replay and radii."""
from decimal import Decimal as D, localcontext
from pathlib import Path

HERE = Path(__file__).resolve().parent


def run():
    with localcontext() as ctx:
        ctx.prec = 70
        solve()


def solve():
    # Rebuild the rates from the heat transfer and heat capacity, independently
    # of the simulated entry heats and the analytical code in origin.py.
    alpha = D('3.6') / 306
    b = (D(11)+D('.57'))*alpha / (D(4186)/306 * D('.025'))
    cold = (-20-33+D('.57'))*alpha
    half = D('.5')

    def last(h, first):
        r = D(0)
        for minutes in [first, 32-first]:
            t = D(minutes) / 60
            h += cold*t
            if h >= 0:
                h /= 1+b*t
                r = D(0)
            else:
                r += (D('.8')-r)*D('.23')*t
        y = -h / D('1.6')
        assert 0 < y < 1
        return -h, r, D('.85')*r*y*y*(3-2*y)

    # Solve for the common START directly using a continuous relaxation of
    # the rounding test, never reading the fitted centre or heat for input.
    def enter(h, eps, step, wetfirst):
        sun = D('.1')
        smooth = (6*sun)**2 * (3-12*sun)
        wet = (224*sun-20*(1-smooth)+11*(1-D('35.36')/11+eps)+D('.57'))*alpha
        dry = (-20+11*(1-eps)+D('.57'))*alpha
        start = (-20+11+D('.57'))*alpha
        for a in ([start,wet,dry] if wetfirst else [start,dry,wet]):
            if step:
                dt = D(step)/3600
                h = a/b+(h-a/b)*(1+b*dt)**(-480//step)
            else:
                h = a/b+(h-a/b)*(-b*D(8)/60).exp()
            assert h > 0
        return h

    def boundary(eps, wetfirst):
        lower, upper = D('.23'), D('.24')
        for _ in range(130):
            h = (lower+upper)/2
            if last(enter(h,eps,10,wetfirst),8)[2]*255 >= half:
                lower = h
            else:
                upper = h
        return (lower+upper)/2

    start = boundary(D(0), True)
    report = (HERE/'origin.txt').read_text().splitlines()
    assert len(report) == 19 and abs(start-D(report[1].split()[1])) < D('1e-12')
    table = [line.split('|')[1:-1] for line in (HERE/'OriginResults.md').read_text().splitlines()
             if line.startswith('| 1/')]
    assert len(table) == 5
    for row, line in enumerate(report[4:]):
        sec, epsilon, gap, p, r, f, byte, digits, htol, ttol = line.split()
        step = int(sec)
        assert step == (10,2,0)[row//5]
        den = 8*16**(row%5)
        assert epsilon == f'1/{den}'
        eps = D(1)/den
        a, b0 = [enter(start,eps,step,w) for w in (True,False)]
        states = [last(h,t) for t in (8,24) for h in (a,b0)]
        contrasts = [v[0]-v[1]-v[2]+v[3] for v in zip(*states)]
        z = [s[2]*255 for s in states]
        k = [int(x+half) for x in z]
        assert ''.join(map(str,k)) == digits and k[0]-k[1]-k[2]+k[3] == int(byte)
        computed = [b0-a,*contrasts]
        shown = [gap,p,r,f]
        if step == 10:
            heat = min(abs(boundary(eps,w)-start) for w in (True,False))
            threshold = min(half-abs(x-y) for x,y in zip(z,k))
            computed.extend([heat, threshold])
            shown.extend([htol, ttol])
            paper = [field.strip() for field in table[row]]
            assert paper[0] == epsilon
            for i, j in enumerate((0,1,3,4,5), 1):
                assert D(paper[i]) == D(f'{computed[j]:.3e}')
        for value, text in zip(computed,shown,strict=True):
            # The continuous control evaluates the exponential in binary64.
            tol = D('2e-17') if step == 0 else D('1e-24')
            assert abs(value-D(text)) <= abs(value)*D('5e-9')+tol, (row,value,text)
    print('PASS 15 independent weather scores, 60 codes, 10 radii and 25 table values')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
