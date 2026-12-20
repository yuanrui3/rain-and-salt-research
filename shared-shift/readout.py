"""Tabulate certified fractions for a common registration across four scores."""
from itertools import product

from area import ranges


DEPTHS = (8,12)
PROJECTIONS = {
    'both_times':(0,1,2,3), 'both_8s':(0,1), 'both_12s':(2,3),
    'rough_8s':(0,), 'normal_8s':(1,), 'rough_12s':(2,), 'normal_12s':(3,)
}


def status(lo, hi):
    return 'present' if lo > 0 else ('absent' if hi == 0 else 'unresolved')


def weights(bins, indices):
    # Uncertainty on a discarded coordinate does not affect a projection.
    # A tied coordinate prevents strict preferences even if another is unknown.
    tied = unknown = 0
    for code, n in bins.items():
        tags = {code[i] for i in indices}
        if '0' in tags:
            tied += n
        elif '?' in tags:
            unknown += n
    return tied, unknown


def readout(records):
    if sorted(records) != list(DEPTHS):
        raise ValueError('missing depth')
    lines = ['depth projection pattern low high total tied unresolved decision']
    previous = {}
    for depth in DEPTHS:
        bins = records[depth]
        size = 4**(depth+1)
        if (sum(bins.values()) != size or any(len(code) != 4 for code in bins)
                or any(type(n) is not int or n<=0 for n in bins.values())):
            raise ValueError('area, count or sign dimensions')
        for name, indices in PROJECTIONS.items():
            bounds = ranges(bins, indices)
            tied, unknown = weights(bins, indices)
            if sum(lo for lo,hi in bounds.values())+tied+unknown != size:
                raise ArithmeticError('unaccounted area')
            for signs in product('-+', repeat=len(indices)):
                code = ''.join(signs)
                lo,hi = bounds[code]
                if not 0 <= lo <= hi <= min(size-tied,lo+unknown):
                    raise ArithmeticError('bad range')
                if (name,code) in previous:
                    a,b = previous[name,code]
                    factor = 4**(depth-DEPTHS[0])
                    if not a*factor <= lo <= hi <= b*factor:
                        raise ArithmeticError('non-nested bounds')
                previous[name,code] = lo,hi
                decision = status(lo,hi)
                lines.append(f'{depth} {name} {code} {lo} {hi} {size} {tied} {unknown} {decision}')
    return '\n'.join(lines)+'\n'
