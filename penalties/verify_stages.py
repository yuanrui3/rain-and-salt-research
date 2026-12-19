"""Verify the released drift rows from the original material outputs."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

import numpy as np

import study

S = study.SURFACE


def fields(state, ref):
    # Recover each hidden stage from ordinary evaluator calls and signed outputs.
    ice = S.mm(state)
    data = {'ice': ice, 'rime': state[..., 1]}
    raw = .85*data['rime']*S.smooth(ice/1.6)
    packed = S.packed(state)[..., 2]/255.
    support = S.smooth((S.packed(ref)[..., 0]/255.-.04)/.90)
    for label, x in [('byte_', packed), ('continuous_', raw)]:
        mask = support[:, [0, 1, 0, 1]]
        base = S.material(x, mask, 'base')[..., 3]
        learned = S.material(x, mask, 'neural')
        data[label+'input'] = x
        data[label+'gated'] = x*mask
        data[label+'base'] = base
        data[label+'rough'] = learned[..., 3]
        data[label+'learned'] = learned[..., 3]-base
        data[label+'normal'] = learned[..., :3]
        data[label+'pre'] = learned[..., :3]/learned[..., 2:3]
    return data


def contrast(x, indices):
    # Scalar values occur once per pair or once per site. Each normal is a vector.
    a, b, c, d = np.moveaxis(x[indices], 1, 0)
    scale = np.sqrt(len(indices)*(16 if x.ndim > 2 else 1))
    return ((c-d)-(a-b)).ravel()/scale


def calculate():
    with redirect_stdout(StringIO()):
        design, folds, ref, _, _ = study.inputs()
        estimates = study.crossfit(design, folds, ref)
    assert int(folds[30]) == 3
    left, right = (fields(estimates[k], ref) for k in ('main', 'both'))
    expected = {}
    for label in ('all', 'omit30'):
        idx = [i for i in range(len(folds)) if label == 'all' or i != 30]
        assert len(idx) == (164 if label == 'all' else 163)
        for stage in left:
            x, y = (np.linalg.norm(contrast(v[stage], idx)) for v in (left, right))
            expected['rms', label, stage] = np.array([x, y, y-x])
        for tag in ('continuous', 'byte'):
            key = ('ms', label, tag)
            for arm, data in [('main', left), ('both', right)]:
                b, l, full = [contrast(data[tag+'_'+k], idx) for k in ('base', 'learned', 'rough')]
                expected[key+(arm,)] = np.array([b@b, l@l, 2*(b@l), full@full])
            expected[key+('difference',)] = expected[key+('both',)] - expected[key+('main',)]
    assert len(expected) == 44
    return expected


def verify(rows, expected):
    seen = set()
    for line in rows:
        cells = line.split()
        if cells[0] == 'rms':
            key = tuple(cells[:3])
            if len(cells) != 7 or key not in expected:
                raise ValueError('rms row')
            d = expected[key][-1]
            if cells[-1] != ('T' if abs(d) <= 1e-9 else 'H' if d > 0 else 'L'):
                raise ValueError('direction')
            numbers = cells[3:-1]
        else:
            key = tuple(cells[:4])
            if len(cells) != 8 or key not in expected:
                raise ValueError('ms row')
            numbers = cells[4:]
        if key in seen:
            raise ValueError('duplicate')
        seen.add(key)
        actual = np.array(numbers, float)
        if not np.allclose(actual, expected[key], atol=1e-15, rtol=1e-9):
            raise ValueError('value')
    if seen != set(expected):
        raise ValueError('missing')


def run():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    report = Path(__file__).with_name('stages.txt').read_text().splitlines()
    expected = calculate()
    rows = report[2:-1]
    verify(rows, expected)
    wrong = rows[0].split()
    wrong[3], wrong[4] = wrong[4], wrong[3]
    i = next(i for i, r in enumerate(rows) if r.startswith('ms all byte difference '))
    cross = rows[i].split()
    cross[6] = str(-float(cross[6]))
    for bad, reason in [
            (rows[:-1], 'missing'), (rows + rows[:1], 'duplicate'),
            ([' '.join(wrong)] + rows[1:], 'value'),
            ([rows[0][:-1]+'H'] + rows[1:], 'direction'),
            (rows[:i] + [' '.join(cross)] + rows[i+1:], 'value')]:
        try:
            verify(bad, expected)
        except ValueError as error:
            if str(error) != reason:
                raise
        else:
            raise AssertionError('accepted corruption')
    print('PASS 32 drift rows, 12 roughness decompositions and five rejected changes')


if __name__ == '__main__':
    run()
