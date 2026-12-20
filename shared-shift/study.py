"""One alignment for two times and two material channels, with exclusion controls."""
from fractions import Fraction

from corners import SHIFT, POINTS, area, corners
from readout import DEPTHS, readout
from measure import originals, compare
from geometry import preference

TIMES = (2,8,12,14,16)
CHANNELS = (('rough',slice(3,4)),('normal',slice(0,3)))
PAIRS = (('neural','omitted'), ('table','omitted'), ('neural','table'))
LIVE = (8,12)


def reference(text):
    rows = {}
    for line in text.splitlines()[1:]:
        t, ch, first, second, mode, crossing, *rest = line.split()
        if mode != 'common':
            continue
        key = int(t),ch,first,second
        if len(rest) != 9 or key in rows:
            raise ValueError('duplicate or incomplete controls')
        rows[key] = rest[:6]
    expected = {(t,ch,a,b) for t in TIMES for ch,_ in CHANNELS for a,b in PAIRS}
    if rows.keys() != expected:
        raise ValueError('missing translation bounds')
    return rows


def check(key, grid, denominator, recorded):
    if set(grid) != set(POINTS) or denominator <= 0:
        raise ValueError('invalid grid')
    low,high = min(grid.values()),max(grid.values())
    origin = grid[0,0]
    def fmt(k):
        return format(float(Fraction(k,denominator)),'.12e')
    summary = [fmt(origin),fmt(origin),preference(origin,origin),
               fmt(low),fmt(high),preference(low,high)]
    if summary != recorded:
        raise ValueError('different marginal bounds')
    t,channel,a,b = key
    if t not in LIVE:
        if low or high:
            raise ValueError('expected tied control')
    elif b == 'omitted' and high >= 0:
        raise ValueError('contact advantage no longer strict')


def joint(tables, recorded):
    if set(tables) != set(TIMES):
        raise ValueError('wrong clock')
    active = []
    for t in TIMES:
        for ch,cols in CHANNELS:
            differences = []
            for a,b in PAIRS:
                grid, unit = corners(*(tables[t][name][...,cols] for name in (a,b,'target')))
                key = (t,ch,a,b)
                check(key,grid,unit,recorded[key])
                differences.append(grid)
            first, second, direct = differences
            # Same integer unit, same registration, same predictions and same target.
            if any(first[p]-second[p] != direct[p] for p in POINTS):
                raise ArithmeticError('paired scores disagree')
            if t in LIVE:
                active.append(direct)
    return active


def report(active):
    if len(active) != 4:
        raise ValueError('four channels required')
    word = ''.join('+' if v[0,0]>0 else '-' if v[0,0]<0 else '0' for v in active)
    bins = {depth:area(active,depth) for depth in DEPTHS}
    counts = [f'{d} {s} {n}' for d in DEPTHS for s,n in sorted(bins[d].items())]
    return ('origin '+word+'\n'+'depth partial_pattern cells\n'+'\n'.join(counts)+'\n'
            +readout(bins))


def active_fields():
    published = reference((SHIFT/'results.txt').read_text(encoding='ascii'))
    table = compare.trial.fit(*compare.trial.training())
    tables = {t:originals(t,table) for t in TIMES}
    return joint(tables,published)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    print(report(active_fields()), end='')
