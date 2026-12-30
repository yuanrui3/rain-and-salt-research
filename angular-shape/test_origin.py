"""A derivative at the end of the sweep gives a stronger synthetic test."""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
from itertools import combinations
from shape import Root, ZERO, ONE, NODES, SUBSETS


def r(i,j=1):
    return Root(F(i,j))


def cardinal(ids,i):
    p = [ONE]
    for j in ids:
        if i != j:
            p = [(a-NODES[j]*b)/(NODES[i]-NODES[j])
                 for a,b in zip([ZERO]+p,p+[ZERO])]
    return p


def independent(ids):
    # Solve for coefficients of the interpolant to alternating signed data
    # independently of the algebraic basis and the cardinal polynomials.
    x = [1-v for v in [D(1),D('.75').sqrt(),D('.5'),D(0),
                       D('-.5'),-D('.75').sqrt(),D(-1)]]
    mat = []
    for i,sign in zip(ids,(-1,1,-1,1)):
        a = x[i]
        mat.append([D(1),a,a*a,a*a*a,sign*(D('.25')+a*(a-D('.125')))/8])
    for k in range(4):
        pivot = mat[k][k]
        mat[k] = [z/pivot for z in mat[k]]
        for j in range(4):
            if j != k:
                mat[j] = [z-mat[j][k]*w for z,w in zip(mat[j],mat[k])]
    return 1/(64*mat[1][-1])


def strict(y):
    z = [v+x*x*x*x*x*x*r(1,65536) for v,x in zip(y,NODES)]
    for ids,w in SUBSETS.items():
        assert sum((a*z[i] for a,i in zip(w,ids)),ZERO).sign() == 1
    ids = (0,1,3,6)
    basis = [cardinal(ids,i) for i in ids]
    terms = [b[1]*z[i] for b,i in zip(basis,ids)]
    radius = -sum(terms,ZERO)/sum(map(abs,terms),ZERO)
    assert r(2468,100000) < radius < r(2469,100000)
    corrected = [z[i]*(ONE+r(v.sign())*radius) for i,v in zip(ids,terms)]
    p = [sum((a*v for a,v in zip(row,corrected)),ZERO) for row in zip(*basis)]
    assert p[1] == ZERO and min(p) == ZERO
    for v,x in zip(z,NODES):
        assert not radius < abs(p[0]+x*x*(p[2]+x*p[3])-v)/v


def check():
    y = [(r(1,4)+x*(x-r(1,8)))*r(1,8) for x in NODES]
    strict(y)
    assert len(SUBSETS) == 120 and min(y) > ZERO
    for ids,w in SUBSETS.items():
        v = sum((a*y[i] for a,i in zip(w,ids)),ZERO)
        assert v.sign() == int(len(ids) <= 3)
    scores = {}
    for abc in combinations(range(1,7),3):
        ids = (0,)+abc
        basis = [cardinal(ids,i) for i in ids]
        w = [p[1] for p in basis]
        assert [a.sign() for a in w] == [-1,1,-1,1]
        derivative = sum((a*y[i] for a,i in zip(w,ids)),ZERO)
        assert derivative == r(-1,64)
        radius = -derivative/sum((abs(a)*y[i] for a,i in zip(w,ids)),ZERO)
        with localcontext() as ctx:
            ctx.prec = 90
            assert abs(independent(ids)-radius.decimal()) < D('1e-75')
        corrected = [y[i]*(ONE+r(a.sign())*radius) for a,i in zip(w,ids)]
        p = [sum((a*v for a,v in zip(row,corrected)),ZERO) for row in zip(*basis)]
        assert p[1] == ZERO
        values = [p[0]+x*(p[1]+x*(p[2]+x*p[3])) for x in NODES]
        gaps = [abs(a-b)/b for a,b in zip(values,y)]
        scores[ids] = radius,p,gaps
    assert len(scores) == 20
    assert scores[0,2,3,6][0] == r(1,49)
    target = Root(F(5,949),F(32,2847))
    assert [k for k,v in scores.items() if v[0] == target] == [(0,1,3,6)]
    radius,p,gaps = scores[0,1,3,6]
    assert radius == max(v[0] for v in scores.values()) == max(gaps)
    assert r(2,100) < radius < r(25,1000)
    assert min(p) == ZERO and min(p[0],p[2],p[3]) > ZERO
    assert [i for i,x in enumerate(gaps) if x==radius] == [0,1,3,6]
    lower,_,errors = scores[0,1,3,5]
    assert lower == r(1,41) and errors[-1] == r(3,82) > lower


if __name__ == '__main__':
    check()
    print('PASS endpoint derivative and common cubic certificate')
