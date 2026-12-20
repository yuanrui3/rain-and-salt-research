"""Area certificates for simultaneous signs of bilinear functions."""
from collections import Counter
from itertools import product


def check(fields, depth):
    if type(depth) is not int or not 0 <= depth <= 12:
        raise ValueError('invalid depth')
    if not fields or any(len(row) != 4 or any(type(x) is not int for x in row)
                         for row in fields):
        raise ValueError('expected integer corners in order 00 10 01 11')


def sign(row):
    lo, hi = min(row), max(row)
    if lo == hi == 0:
        return '0'
    if lo >= 0:
        return '+'
    if hi <= 0:
        return '-'
    return '?'


def split(row):
    # Each child has four times its true corner values, preserving the signs.
    a,b,c,d = row
    mid = a+b+c+d
    s,t,u,v = 2*(a+b),2*(c+d),2*(a+c),2*(b+d)
    return (4*a,s,u,mid), (s,4*b,mid,v), (u,mid,4*c,t), (mid,v,t,4*d)


def cover(fields, depth):
    check(fields, depth)
    bins = Counter()
    def walk(rows, remaining):
        word = ''.join(map(sign, rows))
        if '?' not in word or remaining == 0:
            bins[word] += 4**remaining
        else:
            for child in zip(*(split(r) for r in rows), strict=True):
                walk(child, remaining-1)
    walk(fields, depth)
    assert sum(bins.values()) == 4**depth
    return bins


def sweep(fields, depth):
    """Independent count of the same leaf squares by sweeping vertical strips."""
    check(fields, depth)
    n = 2**depth
    bins = Counter()
    for i in range(n):
        # For each vertical side, store bottom height and increment per y step.
        lines = []
        cuts = {0,n}
        for a,b,c,d in fields:
            for x in (i, i+1):
                start = (n-x)*a + x*b
                step = (n-x)*c + x*d - start
                lines.append((n*start, step))
                if step:
                    j = (-n*start)//step
                    # A crossing inside a cell isolates that cell. A crossing
                    # at an integer can also place a zero on the preceding cell.
                    cuts.update(k for k in (j-1,j,j+1) if 0 < k < n)
        edges = sorted(cuts)
        for y,stop in zip(edges,edges[1:]):
            word = ''
            for k in range(0,len(lines),2):
                a,b = lines[k]
                c,d = lines[k+1]
                first,second = a+y*b,c+y*d
                values = first, first+b, second, second+d
                pos = any(t > 0 for t in values)
                neg = any(t < 0 for t in values)
                word += ('?' if neg else '+') if pos else ('-' if neg else '0')
            bins[word] += stop-y
    if sum(bins.values()) != n*n:
        raise ArithmeticError('partition')
    return bins


def ranges(bins, coordinates):
    """Bounds for each strict pattern of a projection, in units of leaf area."""
    if not bins or not coordinates or len(set(coordinates)) != len(coordinates):
        raise ValueError('empty input or repeated coordinate')
    m = len(next(iter(bins)))
    if any(type(i) is not int or not 0 <= i < m for i in coordinates):
        raise ValueError('invalid coordinate')
    reduced = Counter()
    for word, count in bins.items():
        if len(word) != m or set(word)-set('+-0?') or type(count) is not int or count < 0:
            raise ValueError('invalid bin')
        reduced[''.join(word[i] for i in coordinates)] += count
    bounds = {}
    for letters in product('+-', repeat=len(coordinates)):
        key = ''.join(letters)
        hi = sum(n for label,n in reduced.items()
                 if all(u == '?' or u == v for u,v in zip(label,key,strict=True)))
        bounds[key] = reduced[key], hi
    return bounds
