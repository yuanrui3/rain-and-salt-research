"""Check exact distances by vertices of the piecewise linear objective."""
from contextlib import redirect_stdout
from fractions import Fraction as F
from io import StringIO
from itertools import combinations, product
from pathlib import Path
import fold_mass as w


def vertices(p,d):
    if not any(d):
        return F(0)
    distances = []
    for i,j in combinations(range(4),2):
        if d[i]==d[j]:
            continue
        k,l = sorted(set(range(4)) - {i,j})
        for x,y in product((0,p[k]),(0,p[l])):
            mass = 1-x-y
            a = (-x*d[k]-y*d[l]-mass*d[j])/F(d[i]-d[j])
            b = mass-a
            if min(a,b)>=0:
                q = [0]*4
                q[i],q[j],q[k],q[l] = a,b,x,y
                assert sum(q[t]*d[t] for t in range(4))==0
                distances.append(sum(max(0,q[t]-p[t]) for t in range(4)))
    return min(distances,default=None)


def verify(p,d):
    q = w.nearest(p,d)
    value = vertices(p,d)
    if q is None:
        assert min(d)>0 or max(d)<0
        assert value is None
    else:
        assert min(q)>=0 and sum(q)==1 and w.dot(q,d)==0
        assert value == w.tv(p,q)
    return value


def check():
    for d in product((-2,0,1),repeat=4):
        for p in (w.ORIGINAL,w.UNIFORM,(F(1),0,0,0)):
            verify(p,d)
    assert verify(w.UNIFORM,(3,2,1,0))==F(3,4)
    assert verify(w.UNIFORM,(2,2,-1,-1))==F(1,6)
    assert w.tv(w.ORIGINAL,w.UNIFORM)==F(5,164)
    lines = Path(__file__).with_name('influence.txt').read_text().splitlines()
    for name,d in w.data():
        # Difference of squares via sum and difference, indexed by fold label.
        for i in range(4):
            line, = (r for r in lines if r.startswith(f'score {name} fold{i} '))
            a,b = map(F,line.split()[4:6])
            assert (b-a)*(b+a)==d[i]
        assert verify(w.ORIGINAL,d)>F(5,164)
        assert w.dot(w.ORIGINAL,d)*sum(d)>0


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
    out = StringIO()
    with redirect_stdout(out):
        w.report()
    assert out.getvalue() in Path(__file__).with_name('FoldMass.md').read_text()
    print(out.getvalue(),end='')
