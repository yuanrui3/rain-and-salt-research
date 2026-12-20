"""Finite probability checks for a central-symmetry restriction."""
from fractions import Fraction as F
from itertools import product

J = (0,2,1,4,3)
CAPS = (F(0),F(1,10),F(1,4),F(1,2),F(3,4),F(1))


def tv(p):
    return sum(abs(p[i]-p[j]) for i,j in enumerate(J))/2


def common(p,eta):
    q = [min(p[i],p[j]) for i,j in enumerate(J)]
    s = sum(q)
    assert s==1-tv(p) and s>=1-eta
    sym = [v*(1-eta)/s if s else F(0) for v in q]
    residual = [a-b for a,b in zip(p,sym)]
    assert tv(sym)==0 and sum(sym)==1-eta
    assert sum(residual)==eta and min(residual)>=0


def optimize(v,eta):
    avg = [(a+v[j])/2 for a,j in zip(v,J)]
    i,j = avg.index(max(avg)),v.index(max(v))
    p = [F(0)]*5
    p[i] += (1-eta)/2
    p[J[i]] += (1-eta)/2
    p[j] += eta
    assert sum(p)==1 and tv(p)<=eta
    result = (1-eta)*max(avg)+eta*max(v)
    assert result==sum(a*b for a,b in zip(p,v))
    return result


def test():
    functions = [tuple(map(F,v)) for v in ((1,1,1,1,1),(2,0,5,-2,6),
                                             (3,-1,7,4,-8),(5,3,3,4,-3),(0,3,3,0,5))]
    functions += [tuple(-a for a in v) for v in functions]
    count = 0
    distributions = []
    for head in product(range(9),repeat=4):
        if sum(head)>8:
            continue
        p = tuple(F(k,8) for k in (*head,8-sum(head)))
        distributions.append((p,tv(p)))
        for eta in CAPS:
            if tv(p)<=eta:
                common(p,eta)
    assert len(distributions)==495
    for v in functions:
        prev = None
        for eta in CAPS:
            upper = optimize(v,eta)
            assert prev is None or prev<=upper
            prev = upper
            brute = max(sum(x*y for x,y in zip(p,v)) for p,d in distributions if d<=eta)
            assert brute<=upper
            # At these caps both the symmetric and concentrated parts can
            # always be represented by an integer number of eighths.
            if eta!=F(1,10):
                assert brute==upper
            count += 1
    print('PASS',len(distributions),'allocations and',count,'extrema')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    test()
