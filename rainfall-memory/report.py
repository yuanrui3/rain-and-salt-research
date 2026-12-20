"""Aggregate the versioned input after validating the complete selected grid."""
from collections import Counter
from decimal import Decimal, localcontext
from fractions import Fraction
from itertools import product
from pathlib import Path
import sys

from archive import CELLS, read_archive
from boxes import check_optima
from triplets import solve


def exact(value):
    with localcontext() as context:
        context.prec = len(str(abs(value.numerator))) + value.denominator.bit_length() + 2
        text = format(Decimal(value.numerator) / Decimal(value.denominator), 'f')
    if Fraction(text)!=value:
        raise ArithmeticError('nonterminating decimal')
    return text


def analyze(n, grid):
    if (set(grid)!=set(CELLS) or not isinstance(n,int)
            or n < sum(len(row) for row in grid.values())):
        raise ValueError('grid or count')
    for row in grid.values():
        if not 1<=len(row)<=3 or len(set(row))!=len(row):
            raise ValueError('unexpected support')
        for h,t in row:
            if not isinstance(h,Fraction) or not isinstance(t,Fraction) or h<0 or t<1:
                raise ValueError('invalid geometry')
    counts = Counter(map(len,grid.values()))
    lines = [f'selected_rows {n}',f'cells_one_two_three {counts[1]} {counts[2]} {counts[3]}',
             'texture state free_H free_T H_first_H H_first_T T_first_H T_first_T common']
    certificates = {}
    for texture,prep in product(('L','LS','SL'),('R1','R2','R3')):
        visits = [grid[texture,prep,t] for t in range(4,9)]
        weak, conditional = solve(visits)
        # Store in (height, area ratio) order under both priorities.
        height = conditional[0][0]
        area = conditional[1][0][::-1]
        check_optima(visits,height,area)
        for axis,(r,pred,witness) in enumerate(weak):
            values = {pair[axis] for row in visits for pair in row}
            if r and (len(witness)!=4 or not set(witness)<=values
                      or min(v-u for u,v in zip(witness,witness[1:]))!=2*r):
                raise ArithmeticError('invalid packing')
            if max(min(abs(x-p) for p in pred) for x in values)!=r:
                raise ArithmeticError('invalid cover')
        numbers = (weak[0][0], weak[1][0], *height, *area)
        common = 'yes' if height==area else 'no'
        lines.append(' '.join([texture,prep,*map(exact,numbers),common]))
        # Return the underlying witnesses for local inspection only.
        certificates[texture,prep] = (weak, conditional)
    return '\n'.join(lines), certificates


if __name__=='__main__':
    if len(sys.argv)!=2:
        raise SystemExit('Supply the folder containing the two version 1 CSV files.')
    report, _ = analyze(*read_archive(Path(sys.argv[1])))
    print(report)
