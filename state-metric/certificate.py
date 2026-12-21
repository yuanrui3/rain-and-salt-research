"""Certify the displayed result from the printed coefficients, including rounding."""
from collections import Counter
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
# Entries are printed to 13 significant digits and have magnitude below 1e-5.
# This allowance covers half a last place plus conversion to binary64.
EPS = F(6, 10**19)


def proof(lines):
    assert len(lines) == 40
    start, end = lines[-1].split()[2:4]
    lo, hi = F(start), F(end)
    assert 0 < lo < hi < 1 and hi-lo <= F(1, 10**8)
    assert lines[-1].split()[-2:] == ['assignments', '15']
    assert F('0.11232474') < lo < hi < F('0.11232475')
    negative = []
    witnesses = {}
    counts = [Counter() for _ in range(3)]
    for i, line in enumerate(lines[1:34]):
        k, x, y, z, cone, full = line.split()
        assert int(k) == i
        a, b, c = map(F, (x, y, z))
        assert max(abs(a), abs(b), abs(c)) < F(1, 10**5)
        assert a < -EPS and abs(c) > EPS

        def output(t):
            return a+2*(b-a)*t+(a-2*b+c)*t*t

        # On [0,h] these three coefficients multiply (1-u)^2, 2u(1-u), u^2
        # with u=t/h. Each coefficient is a convex combination of entries.
        h = lo if i == 15 else hi
        assert max(a, a+(b-a)*h, output(h)) < -EPS
        if i == 15:
            assert output(hi) > EPS

        # With both diagonals negative, use a determinant bound or exhibit
        # an explicit positive value at one of two nonnegative mixtures.
        if c < 0 and (a+EPS)*(c+EPS) > (abs(b)+EPS)**2:
            assert cone == full == 'negative'
            negative.append(i)
        else:
            assert cone == full == 'mixed'
            if c < 0:
                candidates = [t for t in (F(1,2), F(1,3)) if output(t) > EPS]
                assert candidates
                witnesses[i] = candidates[0]
        for counter, t in zip(counts, (F(0), F(1,2), F(1)), strict=True):
            assert abs(output(t)) > EPS
            if i:
                counter['lower' if output(t) < 0 else 'higher'] += 1
            else:
                assert (output(t) < 0) == (t == 0)
    assert negative == [5,19,31]
    assert witnesses == {3:F(1,3), 7:F(1,2), 22:F(1,2), 26:F(1,3)}
    assert counts == [{'lower':32}, {'lower':5,'higher':27}, {'lower':7,'higher':25}]
    for name, row in zip(('cone','plane'), lines[34:36], strict=True):
        assert row == f"{name} original mixed others ('mixed', 29) ('negative', 3)"
    for k, row in enumerate(lines[36:39]):
        fields = row.split()
        assert fields[:4] == ['t', str(F(k,2)), 'original', 'H' if k else 'L']
        assert list(map(int, fields[-3:])) == [counts[k]['lower'], 0, counts[k]['higher']]


def run():
    lines = (HERE/'scores.txt').read_text().splitlines()
    proof(lines)
    for number, column, replacement in [(1,0,'1'),(16,2,'0'),(4,3,'-1e-6'),
                                         (35,-1,'4)'),(37,-1,'1'),(39,2,'0')]:
        fault = lines.copy()
        row = fault[number].split()
        row[column] = replacement
        fault[number] = ' '.join(row)
        try:
            proof(fault)
        except AssertionError:
            continue
        raise AssertionError(number)
    print('PASS rounded coefficients, first loss, four positive mixtures and six rejected edits')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
