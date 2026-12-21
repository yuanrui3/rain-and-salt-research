"""Integration on invented histories only, including changes to the archive."""
from decimal import localcontext
from math import sin,cos
import numpy as np
from test_pole_score import pair
from pole_score import evaluate as pole
from circle_score import evaluate,measure,decision
from circle_verify import verify,independent
from circle_field import bounds


def invented():
    source = pair(3/512,False)
    source[8][:,210,:] = [-sin(.01),0,cos(.01)]
    return source


def baseline(label,source):
    data = {}
    for s in pole(label,source):
        w = s.split()
        if w[0]=='cell':
            data[(*w[1:4],int(w[4]))] = float(w[8])**2-float(w[7])**2
    return data


def check(label,source,base,rows):
    archive = iter(rows)
    verify(label,source,base,archive)
    assert next(archive,None) is None


def analytical():
    for values,expected in [((-3.,-2.,-1.),'pooled'),((0.,-2.,-1.5),'lengths'),
                            ((.1,-1e-12,-2e-12),'circle'),((1.,0.,-1e-12),'none')]:
        assert decision(*values)==expected
    original = np.tile([0.,0.,1.],(2,221,1))
    raw = original.copy()
    raw[0,0] = (.6,0.,.8)
    # Set one unflagged chord to a known length in a direction unrelated
    # to the flagged endpoint error.
    r = .323
    original[1,0] = (0,r*np.sqrt(1-r*r/4),1-r*r/2)
    flags = (original==[0.,0.,1.]).all(axis=2)
    fixed = raw.copy()
    fixed[flags] = (0,0,1)
    shift = np.sum((original-raw)**2,axis=2)
    assert abs(shift[1,0]-r*r)<1e-15
    # Cross term = twice the product of the two vertical errors.
    target = (-.4-.2*r*r)/221
    main = measure(original,raw,fixed,flags,target)
    with localcontext() as ctx:
        ctx.prec = 56
        other = independent(original,*raw)
    assert main[2]==other[2]=='circle'
    assert list(main[1])==other[1] and main[3]==other[3]=='I'+'.'*220
    np.testing.assert_allclose(main[0],list(map(float,other[0])),rtol=0,atol=1e-14)
    # Redacting all hidden directions still leaves exactly the same bound.
    original[1,0,1] *= -1
    assert main==measure(original,raw,fixed,flags,target)
    try:
        bounds([])
    except ValueError:
        pass
    else:
        raise AssertionError('accepted empty field')


def run():
    analytical()
    source = invented()
    base = baseline('analytic',source)
    rows = list(evaluate('analytic',source,base))
    assert len(rows)==33 and sum(r.startswith('primary ') for r in rows)==1
    check('analytic',source,base,rows)
    for i,new in ((0,'unknown'),(4,'999'),(8,'123'),(9,'1.25'),(12,'nan'),
                  (15,'0.7'),(16,'-0.2'),(17,'wrong'),(18,'U'*221)):
        change = rows.copy()
        tokens = change[0].split()
        assert tokens[i]!=new
        tokens[i] = new
        change[0] = ' '.join(tokens)
        try:
            check('analytic',source,base,change)
        except AssertionError:
            continue
        raise AssertionError('accepted edited archive')
    mixed()


def mixed():
    from test_visit_stream import toy
    from visit_verify import unpack
    source = invented()
    for j,t in enumerate((2,3,7,8)):
        for q in (0,1):
            source[t][q] = toy(50+j+q)
            source[t][q,j+q::4] = (0.,0.,1.)
    # A prior reader rejected the fixture solely because it barred any
    # terminal tie. Both writers emitted the same digit in this example.
    sample = [source[t][1] for t in (2,7,8,14)]
    ties = unpack(sample,'Commit')[2]
    assert (3,13,'-7/2',-4,-4) in ties
    base = baseline('neural',source)
    check('neural',source,base,list(evaluate('neural',source,base)))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run()
    print('PASS synthetic archives, retained tie, margin, orientation and nine mutations')
