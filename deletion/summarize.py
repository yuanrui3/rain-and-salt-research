"""Independent reduction of archived out-of-fold scores and deletion indices."""
from collections import Counter
from contextlib import redirect_stdout
from decimal import Decimal as D
from io import StringIO
from itertools import product
from math import fsum, sqrt
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT/'penalties'))
import study
import verify_influence

NAMES = ('ice','byte_rough','byte_normal','continuous_rough','continuous_normal')
SIGNS = 'LTH'


def require(ok, message):
    if not ok:
        raise ValueError(message)


def direction(number):
    if abs(number) <= D('1e-9'):
        return 'T'
    return 'L' if number < 0 else 'H'


def previous():
    with redirect_stdout(StringIO()):
        x, folds, reference, _, _ = study.inputs()
        predictions = study.crossfit(x, folds, reference)
    a, b = (verify_influence.fields(predictions[key], reference) for key in ('main','both'))
    def mean(v, excluded):
        keep = [y*y for i,y in enumerate(v) if i != excluded]
        return D.from_float(sqrt(fsum(keep)/len(keep)))
    return folds, {(j,name): (mean(a[name], j), mean(b[name], j))
                   for name in NAMES for j in range(-1, 164)}


def read(lines, prior):
    folds, values = prior
    require(len(lines) == 821, 'missing cases')
    data = {}
    for line in lines[1:]:
        row = line.split()
        require(len(row) == 16, 'columns')
        j, fold, name = int(row[0]), int(row[1]), row[2]
        require(0 <= j < 164 and name in NAMES and (j,name) not in data, 'case identity')
        require(fold == folds[j], 'fold identity')
        numbers = list(map(D, row[3:14]))
        require(all(y.is_finite() for y in numbers), 'finite')
        a, b, d, e, f, g, h, k, m, drop, refit = numbers
        require(min(a,b,e,f,h,k) >= 0, 'negative RMS')
        for case, lo, hi in ((-1,a,b),(j,e,f)):
            x, y = values[case,name]
            require(max(abs(x-lo), abs(y-hi)) < D('1.01e-9'), 'objective order')
        for lhs, rhs in ((d,b-a), (g,f-e), (m,k-h), (drop,g-d), (refit,m-g), (drop+refit,m-d)):
            require(abs(lhs-rhs) <= D('1e-17'), 'score arithmetic')
        require(row[14:] == [direction(g),direction(m)], 'direction')
        data[j,name] = (direction(g),direction(m),refit)
    return data


def reduce_table(data):
    print('channel fixed_by_full_LL_LT_LH_TL_TT_TH_HL_HT_HH min_index min_change max_index max_change')
    for name in NAMES:
        group = [data[i,name] for i in range(164)]
        matrix = Counter((a,b) for a,b,_ in group)
        moves = [x[2] for x in group]
        low, high = min(moves), max(moves)
        def where(z):
            return ','.join(str(i) for i,v in enumerate(moves) if v == z)
        counts = [matrix[p] for p in product(SIGNS, repeat=2)]
        require(sum(counts) == 164, 'count')
        print(name, *counts, where(low), f'{low:.12e}', where(high), f'{high:.12e}')
    for precision in ('byte', 'continuous'):
        channels = ('ice', precision+'_rough', precision+'_normal')
        for position, label in enumerate(('fixed','full')):
            failed = [str(j) for j in range(164)
                      if ''.join(data[j,c][position] for c in channels) != 'LHH']
            print(precision, label, 164-len(failed), 'of 164 fail', ','.join(failed) or 'none')


def faults(lines, prior):
    for column, error in ((None,'missing cases'),(1,'fold identity'),(3,'objective order'),
                          (14,'direction'),(15,'direction'),(13,'score arithmetic')):
        altered = lines.copy()
        if column is None:
            altered.pop()
        else:
            row = altered[1].split()
            if column == 3:
                row[3], row[4] = row[4], row[3]
            elif column in (14,15):
                row[column] = 'H' if row[column] == 'L' else 'L'
            elif column == 1:
                row[1] = str((int(row[1])+1)%4)
            else:
                row[column] = str(D(row[column])+D('1e-5'))
            altered[1] = ' '.join(row)
        try:
            read(altered, prior)
        except ValueError as exc:
            require(str(exc) == error, 'unexpected rejection')
        else:
            raise AssertionError(error)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    lines = (HERE/'scores.txt').read_text(encoding='ascii').splitlines()
    prior = previous()
    data = read(lines, prior)
    faults(lines, prior)
    reduce_table(data)
