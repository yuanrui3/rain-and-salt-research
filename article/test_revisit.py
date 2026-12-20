"""Recompute the return claims and test the continuous criterion by row reduction."""
from fractions import Fraction as Q
from math import sqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def rows(path):
    return [line.split() for line in (ROOT / path).read_text().splitlines()]


def one(data, *key):
    result, = [r[len(key):] for r in data if r[:len(key)] == list(key)]
    return result


def rank(matrix):
    basis = {}
    for values in matrix:
        vector = list(map(Q, values))
        for k, row in basis.items():
            vector = [x - vector[k]*y for x, y in zip(vector, row, strict=True)]
        pivot = next((i for i, x in enumerate(vector) if x), None)
        if pivot is not None:
            basis[pivot] = [x/vector[pivot] for x in vector]
    return len(basis)


def criterion(data):
    def pair(s):
        a, b = map(int, s.split(','))
        return a, b
    sensor, left, right = one(data, 'sensors_cm')
    assert (sensor, left, right) == ('1,0', '-6,0', '1,0')
    boxes = [r for r in data if r[0] == 'box']
    assert len(boxes) == 8
    for _, origin, length, spans, dim, effect, off, on in boxes:
        x, y = pair(length)
        assert int(dim) == (x > 0) + (y > 0)
        fixed = [(int(not x), 0), (0, int(not y))]
        e, f = pair(effect)
        assert (e, f) == tuple(a-b for a, b in zip(pair(on), pair(off), strict=True))
        target = [(e, 0), (0, f)]
        # A zone's deepest sensor is live exactly when some stamped film remains.
        a, b = pair(on)
        probes = [(int(a > 0), 0), (0, int(b > 0))]
        methods = {'masks': [], 'stamp_sum': [pair(on)], 'both_sums': [pair(on), pair(off)],
                   'one_depth': probes[1:], 'two_depths': probes}
        for name, measured in methods.items():
            _, bound, _ = one(data, 'cell', name, origin)
            rows_a = fixed + measured
            assert (rank(rows_a) == rank(rows_a + target)) == (Q(bound) == 0)
    assert one(data, 'box', '32,64') == ['32,32', '31,32', '2', '41,32', '0,0', '41,32']


def article(text, appendix, counts, single, zones):
    section = text.split('### 3.5 ')[1].split('## 4.')[0]
    forward = counts[:len(counts)//2]
    reverse = counts[len(counts)//2:]
    assert forward[0][0] == 'forward' and reverse[0][0] == 'reverse'
    assert forward[0][1:] == reverse[0][1:] and forward[1:] == reverse[1:]
    def motion(test, method):
        n, ids, absent, mean, _, ties = one(forward, test, method)
        assert ids == '216' and absent == 'none'
        return int(n), int(ties), float(mean)
    n, ties, _ = motion('adjacent', 'Flip')
    assert n == ties and f'All {n:,} adjacent comparisons indicated stability.' in section
    gaps, ties, angle = motion('gap', 'Flip')
    assert not ties and f'Across all {gaps} gaps the normals changed, by {angle:.2f}°' in section
    repeat, ties, _ = motion('repeat', 'Sliding')
    _, moving_ties, drift = motion('adjacent', 'Sliding')
    assert repeat == ties and not moving_ties
    assert f'passed all {repeat} return comparisons despite changing by {drift:.2f}°' in section
    assert one(single, 'classes', 'both')[-1] == '1/97'
    assert one(single, 'classes', 'depth1')[-1] == '97/97'
    assert 'in just 1 of 97 uniform drying cases' in section and 'resolved all 97' in section
    criterion(zones)
    line = one(zones, 'bound', 'both_sums', 'continuous')
    assert line[0] == '2' and line[-1] == 'attained'
    assert one(zones, 'bound', 'both_sums', 'grid')[0] == '1'
    assert one(zones, 'bound', 'one_depth', 'continuous')[0] != '0'
    assert one(zones, 'bound', 'two_depths', 'continuous')[0] == '0'
    distance = sqrt(Q(line[4]))
    assert 'two of eight mask regions ambiguous' in section
    assert 'integer grid detected only one' in section
    assert f'{distance:.6f} mm RMS' in section and f'{distance/2:.6f} mm RMS' in section
    assert 'One depth measurement in each zone resolved every case' in section
    assert '41 and 32 wet sites' in appendix and 'spans are only 31 and 32' in appendix


def run():
    main = (ROOT/'PAPER.md').read_text()
    extra = (ROOT/'Appendices.md').read_text()
    data = [rows(f) for f in ('motion/returns.txt', 'contact/return_loss.txt', 'contact/zones.txt')]
    article(main, extra, *data)
    changes = [('2,016 adjacent', '2,015 adjacent'), ('11.09°', '11.90°'),
               ('7.34°', '7.43°'), ('216 return comparisons', '215 return comparisons'),
               ('1 of 97', '4 of 97'), ('resolved all 97', 'resolved all 96'),
               ('two of eight mask', 'one of eight mask'), ('0.063469', '0.063468'),
               ('0.031734', '0.031735'), ('31 and 32', '32 and 32')]
    for old, new in changes:
        try:
            article(main.replace(old, new), extra.replace(old, new), *data)
        except AssertionError:
            continue
        raise AssertionError(old)
    print('PASS repeat-view and contact claims, 40 rank decisions and ten rejected edits')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
