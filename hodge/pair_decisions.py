"""Read full precision scores, retaining every failed comparison."""
from collections import Counter
from itertools import product
from math import isclose, isfinite
from pathlib import Path
from pair_score import HEADER, TIMES, MATERIALS, GRIDS, model

HERE = Path(__file__).resolve().parent
COMPARISONS = (('Arc', 'Linear'), ('Coupled', 'Separate'),
               ('Chart', 'Separate'), ('Linear', 'Chart'))
PRIMARY = (12, 'analytic', 'Split', 'out')
EPS = 1e-12


def require(ok):
    if not ok:
        raise ValueError('invalid paired score archive')


def parse(lines):
    iterator = iter(lines)
    require(next(iterator, '') == HEADER)
    data = {}
    for line in iterator:
        time, mat, code, grid, mode, size, status, down, *values = line.split()
        key = int(time), mat, code, grid, mode
        require(key not in data and len(values) == 5)
        require(size == ('0' if status == 'encode' else '476'))
        if status in ('encode', 'decode'):
            require([down]+values == ['-']*6)
            data[key] = None
            continue
        require(status in ('down', 'ok') and 0 <= int(down) <= 442)
        require((status == 'ok') == (int(down) == 0))
        e, d, c, length, direction = map(float, values)
        require(all(isfinite(x) and x >= 0 for x in (e, d, c, length, direction)))
        require(e <= 2+EPS and c <= 2+EPS and d <= 4+EPS)
        require(isclose(e*e, c*c + d*d/4, rel_tol=1e-12, abs_tol=1e-28))
        require(isclose(d*d, length+direction, rel_tol=1e-12, abs_tol=1e-26))
        data[key] = (e, d, c, length, direction) if status == 'ok' else None
    require(set(data) == set(product(TIMES, MATERIALS, model.CODECS, GRIDS, model.MODES)))
    return data


def signs(data, case, left, right):
    a, b = data[case+(left,)], data[case+(right,)]
    if a is None or b is None:
        return 'XX'
    return ''.join('W' if x-y < -EPS else 'L' if x-y > EPS else 'T'
                   for x, y in zip(a[:2], b[:2], strict=True))


def report(data):
    yield 'primary Arc Linear '+('pass' if signs(data, PRIMARY, 'Arc', 'Linear')
                                in ('WW', 'TW') else 'fail')
    yield 'check time first second E_D delta_E delta_D'
    for t in (12, 8):
        case = t, 'analytic', 'Split', 'out'
        for a, b in COMPARISONS:
            tag = signs(data, case, a, b)
            delta = '- -' if tag == 'XX' else ' '.join(
                format(data[case+(a,)][i]-data[case+(b,)][i], '.17g') for i in (0, 1))
            yield f'check {t} {a} {b} {tag} {delta}'
    labels = 'WW WT WL TW TT TL LW LT LL XX'.split()
    yield 'other spatial first second n '+' '.join(labels)
    for spatial in model.CODECS:
        cases = [k for k in product(TIMES, MATERIALS, [spatial], GRIDS) if k != PRIMARY]
        for a, b in COMPARISONS:
            counts = Counter(signs(data, case, a, b) for case in cases)
            require(sum(counts[x] for x in labels) == len(cases))
            yield f'other {spatial} {a} {b} {len(cases)} '+' '.join(str(counts[k]) for k in labels)


if __name__ == '__main__':
    scores = parse((HERE/'pair_scores.txt').read_text().splitlines())
    for line in report(scores):
        print(line)
