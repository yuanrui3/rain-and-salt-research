"""Decompose the two-second normal interaction comparison using reported means."""
from fractions import Fraction as Q
from pathlib import Path
from itertools import product
from typing import NamedTuple

ROOT = Path(__file__).resolve().parent
TILES = tuple(range(72814,72822))
SITES = tuple((u,v) for v in range(4) for u in range(4))
NAMES = ('anchored','offset','level','change')


def avg(seq):
    values = tuple(seq)
    return sum(values,Q(0))/len(values)


class Split(NamedTuple):
    direct_group: Q
    basis_group: Q
    mix: Q
    placement: Q
    gap: Q


def split(d,b,l,f):
    """All losses are site means. f is the share assigned to basis by Level."""
    if not 0 < f < 1:
        raise ValueError('need both choices among the probes')
    # Conditional means of basis minus direct with each choice fixed.
    gd = (b-l)/(1-f)
    gb = (l-d)/f
    blind = (1-f)*d + f*b
    mix, placement = b-blind, blind-l
    assert mix+placement==b-l
    assert placement==f*(1-f)*(gd-gb)
    assert (1-f)*gd+f*gb==b-d
    return Split(gd,gb,mix,placement,b-l)


def read(text):
    flags, cells = {}, {}
    for line in text.splitlines():
        row = line.split()
        if len(row)==7 and row[0].isdigit() and int(row[0]) in TILES:
            p,level,change,diff,selected,all_b,changed = map(int,row)
            if p in flags or all_b!=64 or changed!=64-selected or not 0<selected<64:
                raise ValueError('sampled masks')
            if not (selected<=level<=selected+960 and all_b<=change<=1024 and
                    changed<=diff<=changed+960):
                raise ValueError('tile masks')
            flags[p] = (level,change,diff,selected,all_b,changed)
        if row[:1]==['2']:
            step,u,v,p = map(int,row[:4])
            key = (p,(u,v),row[4])
            if len(row)!=13 or key in cells or Q(row[6])<0:
                raise ValueError('invalid interaction row')
            cells[key] = Q(row[6])*10**6
    if set(flags)!=set(TILES) or set(cells)!=set(product(TILES,SITES,NAMES)):
        raise ValueError('incomplete tile grid')
    values = {}
    for p,s in product(TILES,SITES):
        d,b,l,c = (cells[p,s,name] for name in NAMES)
        if c!=b:
            raise ValueError('sampled Change differs from pure basis')
        values[p,s] = split(d,b,l,Q(flags[p][3],64))
    return flags,values


def summary(values,sites,tiles=TILES):
    # Standardize to equal tile weights, even for the two conditional means.
    return Split(*(avg(values[p,s][i] for p,s in product(tiles,sites)) for i in range(5)))


def envelope(values):
    gaps = sorted(summary(values,(s,)).gap for s in SITES)
    return [(k,avg(gaps[:k]),avg(gaps[-k:])) for k in range(1,17)]


def lines(values):
    def row(series):
        return ' '.join(f'{float(y):.9f}' for y in series)
    yield 'column row on_direct on_basis mix placement gap'
    for s in SITES:
        yield f'{s[0]} {s[1]} '+row(summary(values,(s,)))
    yield 'all all '+row(summary(values,SITES))
    yield 'tile group on_direct on_basis mix placement gap'
    for p in TILES:
        yield f'{p} corner '+row(summary(values,((0,0),),(p,)))
        yield f'{p} all '+row(summary(values,SITES,(p,)))
    yield 'positions smallest_gap largest_gap'
    for k,a,b in envelope(values):
        yield f'{k} '+row([a,b])


if __name__=='__main__':
    flags,values = read((ROOT/'scores.txt').read_text())
    print('\n'.join(lines(values)))
