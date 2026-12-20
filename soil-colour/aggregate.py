"""Build derived group statistics in memory. Supply the pinned source on stdin."""
from collections import defaultdict
from fractions import Fraction as Q
import sys

from extract import extract, numeric
from shape import CYCLES, Group, SCALE, edges

BANDS = (470, 550, 650)
LEVELS = ('constant', 'integer', 'reported', 'joint')
TOLERANCES = (Q(1,100), Q(5,100), Q(10,100))


def keys(water, temperature):
    return (0, (water+Q(1,2))//1, water, (water, temperature))


def collect(rows):
    tables = {label: defaultdict(list) for label in LEVELS}
    for seq, record in enumerate(rows):
        index, water, temperature, *bands = map(numeric, record)
        for name,key in zip(LEVELS,keys(water, temperature),strict=True):
            tables[name][key].append((seq, index, bands))
    return tables


def derive(rows):
    tables = collect(rows)
    out = ['grouping count singleton_groups', 'repeat size max_pair_product max_triangle_product',
           'edge from_nm to_nm source_index ratio']
    previous = None
    for name, mapping in tables.items():
        entries = [(Group(row[2] for row in block), block) for block in mapping.values()]
        assert sum(len(b) for _, b in entries) == len(rows)
        singles = sum(len(b) == 1 for _, b in entries)
        out.append(f'{name} {len(entries)} {singles}')
        # Tie order is cycle order, then the first row of a group in the source.
        winner, block = max(entries, key=lambda it: (it[0].strongest,
                            -CYCLES.index(it[0].cycle), -it[1][0][0]))
        if previous is not None:
            assert winner.strongest <= previous
        previous = winner.strongest
        lo, hi = winner.bracket()
        assert hi < SCALE
        for g,b in entries:
            for tol in (*TOLERANCES, Q(lo,SCALE), Q(hi,SCALE)):
                g.check(tol)
            assert g.decision(Q(hi,SCALE)) == 'fits'
            if len(b) == 1:
                assert g.strongest == 1
            else:
                out.append(f'repeat {len(b)} {max(g.products[:3])} {max(g.products[3:])}')
        for edge in edges(winner.cycle):
            j,k = edge
            _, identity, bands = block[winner.source[edge]]
            ratio = bands[j]/bands[k]
            assert ratio == winner.ratio[edge]
            out.append(f'edge {BANDS[j]} {BANDS[k]} {identity} {ratio}')
    return '\n'.join(out)+'\n'


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    print(derive(extract(sys.stdin.buffer.read(1696783))), end='')
