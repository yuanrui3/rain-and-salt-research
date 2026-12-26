"""Reconstruct event times and all packed rows using decimal arithmetic."""
from decimal import Decimal as D,localcontext
from restart_score import replay


def row(h,r):
    x = max(-h,D(0))
    def smooth(t):
        t = min(D(1),t)
        return t*t*(3-2*t)
    def code(t,m):
        return int(m*t+D('.5'))
    f = D('.85')*r*smooth(x/D('1.6'))
    return (code(smooth(x/D('1.25')),255),code(min(x/10,D(1)),255),
            code(f,255),code(f,65535))


def audit(seconds):
    results = replay(seconds)
    b = (D(11)+D('.57'))*D('3.6')/(4186*D('.025'))
    def force(t):
        return (11*t+D('.57')-20)/85
    decay = (-b).exp() if not seconds else (1+b/360)**(-360)
    for (first,last),(path,codes,times,exact) in zip(((3,8),(8,3),(0,0)),results,strict=True):
        start = ((force(first)*decay+force(last))*(1-decay)/b if first else D(0))
        a = force(-3)
        onset = (1-b*start/a).ln()/b
        if exact is not None:
            assert abs(float(onset*3600)-exact[0])<1e-9
        h,r = start,D(0)
        observed = [None]*3
        for i in range(721):
            t = D(i)/360
            if not seconds:
                if t<onset:
                    h = a/b+(start-a/b)*(-b*t).exp()
                else:
                    h = a*(t-onset)
                    r = D('.8')*(1-(-D('.23')*(t-onset)).exp())
            elif i:
                h += a/360
                if h>0:
                    h /= 1+b/360
                r = (r+(D('.8')-r)*D('.23')/360) if h<0 else D(0)
            assert max(abs(float(h)-path[i,0]),abs(float(r)-path[i,1]))<1e-10
            packed = row(h,r)
            assert packed==tuple(codes[i])
            for k,flag in enumerate((h<0,packed[0]>0,packed[0]>=11)):
                if flag and observed[k] is None:
                    observed[k] = 10*i
        assert tuple(observed)==times


if __name__=='__main__':
    with localcontext() as ctx:
        ctx.prec = 50
        for step in (0,10):
            audit(step)
    print('Decimal audit matched all 4326 state and code rows and all first event times.')
