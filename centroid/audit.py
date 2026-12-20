"""Independent decision check on serialized results using relative discrepancies."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RADII = (F(0), F(41, 40), F(41, 20))
CAPS = (F(0), F(1, 10), F(1))
SAMPLES = ('S1', 'S2', 'S3')


def sources():
    prior = {}
    for row in (ROOT.parent/'aperture-balance'/'results.txt').read_text().splitlines()[1:19]:
        g, cap, low, high, _, _ = row.split()
        prior[F(g), F(cap)] = F(low), F(high)
    measured = {}
    for row in (ROOT.parent/'cross-view'/'bounds.txt').read_text().splitlines()[1:]:
        sample, band, count, low, high, *directions = row.split()
        if band == '700':
            assert low == high and count == '294' and directions == ['45','0','70','60']
            assert sample not in measured
            measured[sample] = F(low)
    assert set(measured) == set(SAMPLES)
    return prior, measured


def gap(r, ratio):
    # Substitute the archived nominal error directly, without forming A/B.
    a, b = 1+r, (1-r)*ratio
    return max(F(0), (a-b)/(a+b))


def audit(text):
    prior, measured = sources()
    rows = text.splitlines()
    assert len(rows) == 38
    assert rows[0].split() == 'radius_deg delta lower upper width_index'.split()
    assert rows[10].split() == ('radius_deg delta sample min_error_pct_low '
                                'min_error_pct_high at_1pct at_2pct at_5pct').split()
    ranges = {}
    for row, key in zip(rows[1:10], product(RADII, CAPS), strict=True):
        g, cap, l, u, index = row.split()
        assert key == (F(g), F(cap))
        l, u = F(l), F(u)
        assert 1 <= l <= u and l == prior[key][0]
        if index == 'diffuse':
            assert u == 1
        else:
            assert 0 <= int(index) < 2048 and u > 1
        if key[1] == 1:
            assert abs(prior[key][1]-u) <= F(1, 10**15)
        if not key[0]:
            assert u == 1
        ranges[key] = l, u
    for radius in RADII:
        for col in zip(*(ranges[radius, c] for c in CAPS)):
            assert tuple(sorted(col)) == col

    count = 0
    for row, key in zip(rows[11:], product(RADII, CAPS, SAMPLES), strict=True):
        g, cap, sample, low, high, *labels = row.split()
        assert key == (F(g), F(cap), sample)
        l, u = ranges[key[:2]]
        r = measured[sample]
        a, b = gap(r, u), gap(r, l)
        assert 0 <= a <= b <= r
        assert 0 <= 100*a-F(low) < F(1, 10**6)
        assert 0 <= F(high)-100*b < F(1, 10**6)
        for t, value in zip((1, 2, 5), labels, strict=True):
            if a*100 > t:
                assert value == 'excluded'
            elif b*100 < t or r*100 <= t:
                assert value == 'compatible'
            else:
                assert value == 'unresolved'
            count += 1
    assert count == 81
    return ranges


def reject_changes(text):
    rows = text.splitlines()
    count = 0
    for i, row in enumerate(rows[11:], 11):
        fields = row.split()
        for j in range(3, 8):
            changed = fields.copy()
            if j < 5:
                changed[j] = str(F(changed[j])+F(1, 10**6))
            else:
                changed[j] = 'compatible' if fields[j] != 'compatible' else 'excluded'
            try:
                audit('\n'.join(rows[:i]+[' '.join(changed)]+rows[i+1:]))
            except AssertionError:
                count += 1
            else:
                raise AssertionError('altered error or decision accepted')
    assert count == 135


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    text = (ROOT/'results.txt').read_text(encoding='ascii')
    audit(text)
    reject_changes(text)
    print('PASS 9 ratio intervals, 27 error intervals, 81 decisions and 135 alterations')
