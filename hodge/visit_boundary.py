"""Exact ideal coefficient check for a vertical target at a fixed stored scale."""
from fractions import Fraction
from math import isfinite
from struct import unpack_from


def parts(raw):
    if len(raw)!=238:
        raise ValueError('wrong field size')
    cursor = 0
    result = []
    for n in (220,192,13,17):
        p, = unpack_from('<f',raw,cursor)
        if not isfinite(p) or p<0:
            raise ValueError('invalid peak')
        start = cursor+4
        cursor = start+(n+1)//2
        codes = []
        for b in raw[start:cursor]:
            codes.extend([b%16,b//16])
        if any(codes[n:]) or 15 in codes or (p==0 and any(d!=7 for d in codes[:n])):
            raise ValueError('bad padding or coefficient')
        result.append((Fraction(p),[d-7 for d in codes[:n]]))
    return result


def boundaries(committed, raw, check):
    """Return all in-range half steps, even when both writers agree.

    The ideal Split basis is orthonormal. At a vertical target, the true
    chart coefficient is zero. Subtracting the committed predictor gives
    -sum(code*peak/7). Normalize by the current peak/7 exactly.
    """
    ties = []
    history = [parts(payload) for payload in committed]
    for k, ((peak,a),(other,b)) in enumerate(zip(parts(raw),parts(check),strict=True)):
        if peak!=other:
            raise ValueError('peak mismatch')
        for i,(u,v) in enumerate(zip(a,b,strict=True)):
            prev = sum((h[k][0]*h[k][1][i] for h in history),Fraction(0))
            if not peak:
                if prev:
                    raise ValueError('zero scale for nonzero history')
                continue
            x = -prev/peak
            if x.denominator==2 and abs(x)<7:
                lo = x.numerator//2
                if not {u,v}<={lo,lo+1}:
                    raise ValueError('nonadjacent tie code')
                ties.append((k,i,x,u,v))
            elif u!=v:
                raise ValueError('non-tie disagreement')
    return ties
