"""Rational checks of the continuous bound and the fixed-byte failure."""
from itertools import combinations_with_replacement as pairs, product

from nearby import (F,ZERO,X,Y,B,C,D,K,LEFT,RIGHT,analytic,certificate,constants,
                    drift,simulate,code)


def family(a,b,d,k,x,y):
    cp,cr = constants(x,y,b,d,k)
    c = abs(a) or F(1)
    edges = [ZERO,c*x,c*y,c*(x+y+b*x*y)]
    hs = set(edges)
    for v,w in zip(edges,edges[1:]):
        hs.update(((v+w)/2,v+(w-v)/1024,w-(w-v)/1024))
    hs.update((edges[-1]+1,-c*(x+y),-c*y,-c*x,-c*x/2))
    shifts = []
    for h in hs:
        for r in ([ZERO] if h>=0 else [ZERO,F(1,3),F(1)]):
            t = []
            for order in ((x,y),(y,x)):
                _,p,z,f = simulate(h,r,a,b,d,k,order)
                t.append((p,z,f,code(f)))
            shifts.append(tuple(u-v for u,v in zip(*t)))
    count = 0
    for first,second in pairs(shifts,2):
        p,r,f,q = [abs(u-v) for u,v in zip(first,second)]
        assert f<=cp*p+cr*r
        if p==r==0:
            assert q==0
        count += 1
    return count


def table():
    for n,a,b,(p,r,f,q) in certificate():
        assert r==0 and p<0 and f<0 and q==1
        yield f'| {n} | {float(b-a):.5e} | {float(p):.5e} | {float(f):.5e} | {q:+} |'


def run():
    trials = 0
    for (x,y),a,b,d in product([(X,Y),(F(1,4),F(3,8))],(-C,ZERO,C),
                               (B,F(2)),(ZERO,D,F(1))):
        for k in (ZERO,K,1/y,(1/y+1/x)/2,F(999,1000)/x):
            trials += family(a,b,d,k,x,y)
    u,v = K*X,K*Y
    assert (1+B*X)*(v+u*(1-v))>F(4,3)*v
    assert analytic(LEFT)[0][0]<F(1,5) and analytic(RIGHT)[1][0]>F(3,20)
    assert drift(analytic(LEFT),analytic(F(161,1000)))[3]==0
    assert code(F(1,510))==1
    for n in range(255):
        assert code(F(2*n+1,510))==n+1
    for rate in (1/X,2/X):
        try:
            constants(X,Y,B,D,rate)
        except ValueError:
            continue
        raise AssertionError('accepted a saturated shorter step')
    from pathlib import Path
    rows = Path(__file__).with_name('Near.md').read_text('utf8').splitlines()
    assert [r for r in rows if r.startswith('| ') and r[2].isdigit()]==list(table())
    print('PASS',trials,'pairs, phase boundaries, saturation exclusions and all half codes')
    print('\n'.join(table()))


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
