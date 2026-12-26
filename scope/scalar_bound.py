"""Exact squared factor for four independent scalar quantizer inputs."""
from fractions import Fraction as F
from math import inf


def envelope(lines):
    """Yield start, slope and intercept of active lines on the positive half-line."""
    hull = []
    for m,b in sorted(lines, key=lambda line: (line[0], -line[1])):
        if hull and m == hull[-1][1]:
            continue
        while hull:
            start, prev, height = hull[-1]
            hit = F(height-b, m-prev)
            if hit > start:
                break
            hull.pop()
        hull.append((hit if hull else F(0), m, b))
    return hull


def factor(anchors, decoders, weights):
    """Two histories in wet, dry order. Four weights in early then late order."""
    x = tuple(map(F,anchors))
    tables = tuple(tuple(map(F,table)) for table in decoders)
    w = tuple(map(F,weights))
    if (len(x)!=2 or len(tables)!=2 or len(w)!=4 or min(w)<=0 or sum(w)!=1
            or any(not 0<=a<=1 for a in x) or any(len(t)<2 for t in tables)):
        raise ValueError('Expected two unit anchors, two tables and four positive weights summing to one')
    cells = []
    for i, sign in enumerate((-1,1,1,-1)):
        a, table = x[i%2], tables[i%2]
        n = len(table)-1
        direct = table[int(n*a+F(1,2))]
        choices = []
        for k, value in enumerate(table):
            d = max(F(0),abs(a-F(k,n))-F(1,2*n))
            if not d and value != direct:
                return inf
            choices.append((-w[i]*d*d, 2*sign*(value-direct)))
        cells.append(choices)
    best = F(0)
    for orientation in (-1,1):
        events = []
        for i, choices in enumerate(cells):
            for start,m,b in envelope([(m,orientation*b) for m,b in choices]):
                events.append((start,i,m,b))
        active = [(F(0),F(0))]*4
        events.sort()
        for j,(start,i,m,b) in enumerate(events):
            active[i] = m,b
            if j+1<len(events) and events[j+1][0]==start:
                continue
            cost = -sum(line[0] for line in active)
            z = sum(line[1] for line in active)/2
            if cost:
                best = max(best,z*z/cost)
            elif z:
                raise ArithmeticError('Unexpected zero-cost jump')
    return best
