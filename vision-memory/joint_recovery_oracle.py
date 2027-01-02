"""O1am reference construction by conditioning on the two shared camera bits."""
from fractions import Fraction as F
from itertools import product

_METHODS = ('current','persistence','history','fallback')


def _probability(tick, bit, noise):
    # Half-second ticks 9 through 11 are obstructed. Tick 12 is already clear.
    return 1-noise if bit == int(tick <= 11) else noise


def _terms(method, end, gap, noise):
    if gap == end:
        return None
    window = tuple(range(end-3,end+1))
    if method == 'fallback':
        method = 'current' if gap in window else 'history'
    if method == 'history':
        if gap in window:
            return None
        return F(), dict(zip(window, (F(w,65) for w in (8,12,18,27))))
    tick = end if method=='current' else end-1
    if gap == tick:
        return None
    return noise, {tick:1-2*noise}


def _conditional(terms, noise, common):
    intercept, weights = terms
    law = {intercept:F(1)}
    for t,w in weights.items():
        values = ((common[t],F(1)),) if t in common else tuple(
            (bit,_probability(t,bit,noise)) for bit in (0,1))
        new = {}
        for score,mass in law.items():
            for bit,p in values:
                total = score + w*bit
                new[total] = new.get(total,F()) + mass*p
        law = new
    if sum(law.values()) != 1:
        raise ArithmeticError('incomplete conditional distribution')
    return sum((p for value,p in law.items() if 2*value>=1), F())


def joint(method, noise, gap=None):
    """Return exact probabilities ordered 00, 01, 10, 11 or None without support."""
    if method not in _METHODS or type(noise) not in (int,F) or noise not in (0,F(1,8),F(1,4),F(1,2)):
        raise ValueError('undefined method or flip probability')
    if gap is not None and (type(gap) is not int or gap not in range(3,17)):
        raise ValueError('unknown deletion tick')
    p = F(noise)
    terms = [_terms(method,end,gap,p) for end in (12,14)]
    if None in terms:
        return None
    overlap = tuple(t for t in (11,12) if t != gap)
    cells = [F() for _ in range(4)]
    for bits in product((0,1),repeat=len(overlap)):
        common = dict(zip(overlap,bits))
        mass = F(1)
        for t,b in common.items():
            mass *= _probability(t,b,p)
        a,b = (_conditional(term,p,common) for term in terms)
        for i,q in enumerate(((1-a)*(1-b),(1-a)*b,a*(1-b),a*b)):
            cells[i] += mass*q
    if sum(cells)!=1:
        raise ArithmeticError('incomplete joint distribution')
    return tuple(cells)
