"""Score the two published byte paths under the concave-law protocol."""
from fractions import Fraction as F
from decimal import Decimal, localcontext

from concavity import classify, matrix
from concavity_audit import direct, verify


def sample(inputs, path, omit):
    arms = []
    for key in ('main','both'):
        _, packed, coverage = inputs[key][path]
        assert packed.shape == coverage.shape == (164,4)
        rows = []
        for index,(signal,mask) in enumerate(zip(packed,coverage,strict=True)):
            if omit and index == 30:
                continue
            assert all(float(t) == round(255*float(t))/255 for t in signal)
            assert tuple(mask[:2]) == tuple(mask[2:])
            rows.append((tuple(map(F,signal)),tuple(map(F,mask))))
        arms.append(rows)
    return arms


def close_roots(a,b):
    # |sqrt(a)-sqrt(b)| <= 10^-12 by squaring only nonnegative quantities.
    d2 = F(1,10**24)
    v = a+b-d2
    return v <= 0 or v*v <= 4*a*b


def analyse(rows):
    knots,k = matrix(rows)
    result = classify(k)
    scores = verify(rows,knots,k,result)
    return knots,result,scores


def decision(method):
    if method in ('entries','scaled'):
        return 'positive'
    return method


def show(value, root=False):
    if value == 0:
        return '0.0000000000000000e+0'
    with localcontext() as ctx:
        ctx.prec = 80
        v = Decimal(value.numerator)/Decimal(value.denominator)
        return format(v.sqrt() if root else v, '.16e')


def compare(samples):
    first, second = map(analyse,samples)
    assert first[0] == second[0]
    records = []
    for path, (knots, (lower, upper, method, cert), scores) in enumerate((first,second)):
        low,a,b = lower
        high,i,j,x = upper
        other = direct(samples[1-path],knots[i],knots[j],x)
        assert all(close_roots(u,v) for u,v in zip(scores,other,strict=True))
        assert (other[1]>other[0])-(other[1]<other[0]) == (high>0)-(high<0)
        def byte(t):
            return str(round(t*255))
        strings = [
            str(len(samples[path][0])),str(path),str(len(knots)),
            show(low),str(a),str(b),byte(knots[a]),byte(knots[b]),
            show(high),str(i),str(j),byte(knots[i]),byte(knots[j]),str(x),
            *(show(v,root=True) for v in scores),
            decision(method),method,
            str(cert[0]) if cert else '-',show(cert[1]) if cert else '-',
        ]
        records.append(' '.join(strings))
    assert decision(first[1][2]) == decision(second[1][2])
    return records


def run():
    from ranking_inputs import recover
    inputs = recover()
    lines = ['N path knots L a b byte_a byte_b U i j byte_i byte_j share_i '
             'main_rms both_rms decision method iteration margin']
    for omit in (False,True):
        samples = [sample(inputs,path,omit) for path in (0,1)]
        lines.extend(compare(samples))
    print('\n'.join(lines))


if __name__ == '__main__':
    run()
