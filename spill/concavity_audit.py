"""Independent event accumulation and direct four-cell replay with fractions."""
from fractions import Fraction as F


def transform(axis, weights):
    # At t=0 the basis equals .18*f. As the knot moves, every higher
    # frost level contributes .48 per unit t until the knot reaches it.
    remaining = sum(weights)
    y = F(9,50) * sum(x*w for x,w in zip(axis, weights, strict=True))
    values = [y]
    for j in range(1,len(axis)):
        remaining -= weights[j-1]
        y += F(12,25)*remaining*(axis[j]-axis[j-1])
        values.append(y)
    assert remaining == weights[-1]
    assert y == F(33,50) * sum(x*w for x,w in zip(axis, weights, strict=True))
    return values


def accumulate(rows):
    axis = sorted({F(0),F(1)} | {x for arm in rows for f,_ in arm for x in f})
    ids = {v:j for j,v in enumerate(axis)}
    # First accumulate every ordered pair of raw levels, independently
    # of the laws. The coefficient sign depends on the four-cell layout.
    coeff = [[F(0) for _ in axis] for _ in axis]
    for arm, sign in zip(rows, (-1,1), strict=True):
        for signal, mask in arm:
            for i,x in enumerate(signal):
                for j,y in enumerate(signal):
                    same = (i in (1,2)) == (j in (1,2))
                    coeff[ids[x]][ids[y]] += (sign if same else -sign)*mask[i]*mask[j]/len(arm)
    first = [transform(axis, row) for row in coeff]
    return axis, [transform(axis, column) for column in zip(*first, strict=True)]


def direct(rows, low, high, share):
    def response(f,t):
        if f <= t:
            return F(33,50)*f
        return F(33,50)*t + F(9,50)*(f-t)
    scores = []
    for arm in rows:
        total = F(0)
        for signal, mask in arm:
            values = []
            for f,m in zip(signal,mask,strict=True):
                g = share*response(f,low) + (1-share)*response(f,high)
                values.append(F(9,100)+m*g)
            early = values[0]-values[1]
            late = values[2]-values[3]
            total += (late-early)**2
        scores.append(total/len(arm))
    return tuple(scores)


def verify(rows, knots, k, result):
    grid, independently = accumulate(rows)
    assert grid == knots and independently == k
    lower, upper, method, cert = result
    assert lower == min((value,i,j) for i,row in enumerate(k) for j,value in enumerate(row))
    best = None
    for i, row in enumerate(k):
        for j in range(i,len(k)):
            # Midpoint coordinate z=2*x-1. Check all adjacent edges separately.
            a, b, c = row[i], row[j], k[j][j]
            d = a - 2*b + c
            candidates = [-F(1),F(1)]
            if d > 0 and abs(c-a) < d:
                candidates.append((c-a)/d)
            value = min(((a+2*b+c+2*(a-c)*z+d*z*z)/4,
                         i,j,(1+z)/2) for z in candidates)
            if j-i <= 1:
                assert value[0] > 0, 'single-bend comparison disagrees'
            if best is None or value < best:
                best = value
    assert best == upper
    u,i,j,x = upper
    scores = direct(rows, knots[i], knots[j], x)
    assert scores[1]-scores[0] == u
    if lower[0] > 0:
        assert method == 'entries' and cert is None
    elif u <= 0:
        assert method == ('negative' if u < 0 else 'zero-witness') and cert is None
    else:
        verify_scaling(k, method, cert)
    return scores


def verify_scaling(k, method, cert):
    # Replay as Jacobi residual corrections on the scaled system.
    divisor = max(abs(x) for row in k for x in row)
    a = [[(x if i == j else min(x, F(0)))/divisor for j,x in enumerate(row)]
         for i,row in enumerate(k)]
    d = [F(1)]*len(k)
    for step in range(33):
        residual = [1-sum(v*w for v,w in zip(row,d,strict=True)) for row in a]
        if max(residual) < 1:
            assert method == 'scaled' and cert is not None
            # Verify dominance in the transformed matrix itself.
            gaps = []
            for i,row in enumerate(k):
                diag = row[i]*d[i]**2
                radius = sum(abs(v*d[i]*d[j]) for j,v in enumerate(row) if i != j and v < 0)
                gaps.append((diag-radius)/d[i]**2)
            assert min(gaps) > 0 and (step,min(gaps),d) == cert
            return
        if step < 32:
            d = [v+residual[i]/a[i][i] for i,v in enumerate(d)]
    assert method == 'unresolved' and cert is None
