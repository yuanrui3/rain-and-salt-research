"""Run only the frozen fixed-lamp comparison."""
from decimal import Decimal as D, localcontext
from pathlib import Path

from fixed_disk import classify, value
from fixed_matrix import MARGIN, OutsideCap, direct, matrix, scatter


def number(v):
    return D(v.numerator)/D(v.denominator)


def published():
    source = Path(__file__).with_name('lamp.txt')
    chords, signs = {}, {}
    for line in source.read_text().splitlines():
        words = line.split()
        if words[0] != 'projection':
            continue
        _, group, frost, arm, chord = words[:5]
        if arm == 'difference':
            signs[group, frost] = {'increase': 1, 'decrease': -1, 'tie': 0}[words[-1]]
        else:
            chords[group, frost, arm] = D(chord)
    assert len(chords) == 8 and len(signs) == 4
    return chords, signs


def check_witness(raw, ids, p, gap, sign):
    with localcontext() as ctx:
        ctx.prec = 52
        x, y = p
        assert x*x+y*y <= 1
        expected = number(value(gap, p)/(1+x*x+y*y))
        first = direct(raw[0], ids, p)
        second = direct(raw[1], ids, p)
        assert sign*expected > 0 and sign*(second-first) > 0
        assert abs(second-first-expected) <= D('1e-19')
        return first, second, expected


def check_matrix(records, ids, data):
    """Six rational lamp settings determine the entire quadratic.

    Evaluate once per arm and path to detect an error in an unselected entry.
    The normalized power error bound for a single arm is 32 sqrt(3) / U.
    """
    from fractions import Fraction as F
    from fixed_matrix import U
    for a, b in [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (F(1, 2), F(1, 2))]:
        p = F(a), F(b)
        calculated = number(value(data, p)/(1+a*a+b*b))
        assert abs(calculated-direct(records, ids, p)) < D(56)/U


def compare(raw, sums, ids, refs, mean_sign):
    paths = []
    for path in range(2):
        low, high = [matrix(arm[path], ids) for arm in sums]
        for arm, (data, reference) in enumerate(zip((low, high), refs)):
            chord = number(data[0]+data[2]+data[5]).sqrt()
            assert abs(chord-reference) <= D('1e-12')
            check_matrix(raw[arm][path], ids, data)
        paths.append(tuple(y-x for x, y in zip(low, high)))
    uniform, witnesses, proofs = classify(paths, MARGIN)
    for path, gap in enumerate(paths):
        print('matrix', path, *gap)
        for sign, passed, count in proofs[2*path:2*path+2]:
            print('proof', path, sign, int(passed), count)
    for sign in (1, -1):
        if sign not in witnesses:
            print('missing', sign)
            continue
        p = witnesses[sign]
        print('witness', sign, *p)
        for path, gap in enumerate(paths):
            scores = check_witness([arm[path] for arm in raw], ids, p, gap, sign)
            print('values', path, *(f'{v:.14e}' for v in scores))
    status = {1: 'positive', -1: 'negative'}.get(uniform, 'mixed' if len(witnesses) == 2 else 'unresolved')
    reversal = 'yes' if -mean_sign in witnesses else 'no' if uniform == mean_sign and uniform else 'unresolved'
    print('decision', status, 'opposes_mean', reversal)


def main():
    from score import observations
    refs, signs = published()
    inputs = {(arm, name): (a, b) for arm, name, a, b in observations()}
    assert len(inputs) == 4
    for frost in ('byte', 'continuous'):
        raw = [inputs[arm, frost] for arm in ('main', 'both')]
        for arm in raw:
            for field in arm:
                assert field.shape == (164, 4, 16, 3) and field.dtype.name == 'float64'
        sums = [[scatter(field) for field in arm] for arm in raw]
        for group in ('all', 'omit30'):
            ids = [i for i in range(164) if group == 'all' or i != 30]
            print('case', frost, group, len(ids), signs[group, frost])
            chords = [refs[group, frost, arm] for arm in ('main', 'both')]
            try:
                compare(raw, sums, ids, chords, signs[group, frost])
            except OutsideCap:
                print('withheld cap check failed')


if __name__ == '__main__':
    with localcontext() as ctx:
        ctx.prec = 52
        main()
