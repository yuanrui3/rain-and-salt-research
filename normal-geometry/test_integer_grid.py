"""Check only invented fixtures. No compressed stamp is loaded."""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
from math import pi
import numpy as np
from angle_box import S, PI, polar, vector, dot, bend
from integer_gap import collect_exact
from integer_audit import verify
from integer_grid import enclose, axes, H, values, M
from lamp_decimal import circle, angle, direction, length, cross, dot as scalar
from tilt import Gap, collect, angles


def within(x,box):
    assert D(box[0]) <= x*S <= D(box[1]), (x,box)


def check():
    table = values(M)
    assert table.shape == (2,65537)
    assert np.all(np.diff(table[1]) <= 0)
    assert np.array_equal(table[0],table[0,::-1])
    rng = np.random.default_rng(909)
    with localcontext() as ctx:
        ctx.prec = 68
        within(circle(ctx.prec),PI)
        for k in (-S,-S+1,-S//2,-1,0,1,S//3,S-1,S):
            x = D(k)/S
            y = (1-x*x).sqrt()
            sine, beta = polar(k)
            within(y,sine)
            within(angle(y,x),beta)
        for _ in range(85):
            a,b = [tuple(row) for row in rng.normal(size=(2,3))]
            u,v = direction(ctx.prec,a), direction(ctx.prec,b)
            ab = scalar(u,v)
            sn = length(cross(u,v))
            within(sn-angle(sn,ab)*ab,bend(dot(vector(a),vector(b))))
    z = (0.,0.,1.)
    flat = ([z],[0])
    case = ([z],[1/16])
    model = collect_exact([(case,flat)])
    lo,hi,idx,guard,margin = enclose(model,16,256)
    assert lo <= F(1,768) <= hi and idx == 0
    assert hi-lo <= 2*guard+margin+F(1,10**18)
    # Four equal and opposite changes in direction have a positive
    # constant term even with a zero signed chord.
    corners = [(i*.60,j*.48,.64) for i in (1,-1) for j in (1,-1)]
    fixed = (corners,[1,-1,-1,1])
    box = collect_exact([(fixed,flat)])
    assert all(round(v/S,6)==.084560 for v in box[0])
    assert box[1] < S//10**18
    expected = np.array(list(axes(64)))/H
    assert expected.shape == (16385,3)
    assert np.max(abs(np.linalg.norm(expected,axis=1)-1)) < 2/H
    for j in (0,1,2,257,15997,16384):
        i,k = (0,0) if not j else (1+(j-1)//256,(j-1)%256)
        assert np.max(abs(expected[j]-angles(i*pi/128,k*pi/128))) <= 1/H
    # Compare the interval maximum against vertices and interior samples.
    def make():
        return (rng.normal(size=(4,3)),[1/16,-1/16,-1/16,1/16])
    examples = [(make(),make()) for _ in range(4)]
    model = collect_exact(examples)
    record = enclose(model,16,128)
    verify(examples,model,record,16,128)
    lo,hi,pos,guard,margin = record
    try:
        verify(examples,model,(lo+F(1,2**75),hi,pos,guard,margin),16,128)
    except AssertionError:
        pass
    else:
        raise AssertionError('perturbed integer endpoint accepted')
    direct = Gap(*collect(examples))
    ix = np.arange(1024)
    vertices = np.vstack(([0.,0.,1.],angles((1+ix//64)*pi/32,ix%64*pi/32)))
    assert float(lo) <= direct(vertices)[pos] <= direct(vertices).max() <= float(hi)
    samples = angles(rng.uniform(0,pi/2,5000),rng.uniform(0,2*pi,5000))
    assert direct(samples).max() <= float(hi)
    # Synthetic exact cancellations and pre-cast overflow rejection.
    zero = enclose(collect_exact([(case,case)]),16,32)
    assert zero[0] <= 0 <= zero[1]
    assert enclose(collect_exact([(flat,flat)]),16,32)[:2] == (0,0)
    try:
        enclose(((0,0),S,[(vector(z), ((S,S),)*3)]),16,64)
    except AssertionError:
        pass
    else:
        raise AssertionError('unsafe integer product accepted')
    print('PASS integer enclosures, pole, 85 bends, 16,385 axes and overflow rejection')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('enable assertions')
    check()
