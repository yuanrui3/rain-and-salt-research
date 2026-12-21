"""Check the archived disk proof with rational interpolation at every split."""
from fractions import Fraction as F
from math import comb
from pathlib import Path
from unittest.mock import patch

import fixed_disk as disk
from fixed_matrix import MARGIN


def interpolate_check(b, f):
    for i in range(5):
        x = F(i, 4)
        # Evaluate the polynomial in the Bernstein basis without recursion.
        represented = sum(F(comb(4, j)*i**j*(4-i)**(4-j), 256)*b[j] for j in range(5))
        assert represented == f(x)


def checked_coefficients(m, s):
    def homogeneous(t):
        x, y, z = s[0]*(1-t*t), 2*s[1]*t, 1+t*t
        a, b, c, d, e, f = m
        return x*(a*x+b*y+d*z)+y*(b*x+c*y+e*z)+z*(d*x+e*y+f*z)
    b = coefficients(m, s)
    interpolate_check(b, homogeneous)
    return b


def checked_split(b):
    def parent(x):
        return sum(v*comb(4, i)*x**i*(1-x)**(4-i) for i, v in enumerate(b))
    left, right = split(b)
    interpolate_check(left, lambda x: parent(x/2))
    interpolate_check(right, lambda x: parent((x+1)/2))
    return left, right


coefficients, split = disk.coefficients, disk.split


def validate(paths, margin=MARGIN):
    with patch.object(disk, 'coefficients', checked_coefficients), patch.object(disk, 'split', checked_split):
        return disk.classify(paths, margin)


def audit(lines):
    it = iter(lines)
    cases = 0
    for frost in ('byte', 'continuous'):
        for group in ('all', 'omit30'):
            header = next(it).split()
            assert header[:3] == ['case', frost, group]
            assert int(header[3]) == (164 if group == 'all' else 163)
            mean_sign = int(header[4])
            assert mean_sign == (-1 if (frost, group) == ('continuous', 'omit30') else 1)
            row = next(it)
            if row == 'withheld cap check failed':
                continue
            paths, recorded = [], []
            for path in range(2):
                line = (row if path == 0 else next(it)).split()
                assert line[:2] == ['matrix', str(path)] and len(line) == 8
                paths.append(tuple(map(F, line[2:])))
                for sign in (1, -1):
                    label, idx, direction, passed, count = next(it).split()
                    assert (label, int(idx), int(direction)) == ('proof', path, sign)
                    assert passed in ('0', '1')
                    recorded.append((sign, bool(int(passed)), int(count)))
            uniform, found, proofs = validate(paths)
            assert proofs == recorded
            for sign in (1, -1):
                line = next(it).split()
                if sign not in found:
                    assert line == ['missing', str(sign)]
                    continue
                assert line[:2] == ['witness', str(sign)]
                p = tuple(map(F, line[2:]))
                assert found[sign] == p
                norm = 1+sum(t*t for t in p)
                assert norm <= 2
                for path, matrix in enumerate(paths):
                    fields = next(it).split()
                    assert fields[:2] == ['values', str(path)]
                    a, b, gap = map(F, fields[2:])
                    expected = disk.value(matrix, p)/norm
                    assert sign*expected*norm > MARGIN
                    assert abs(expected-gap) <= abs(expected)*F(1, 10**13)
                    assert min(a, b) >= 0 and abs(b-a-gap) <= (a+b)*F(1, 10**13)+F(1, 10**19)
            status = 'mixed' if len(found) == 2 else 'unresolved'
            if uniform:
                status = 'positive' if uniform == 1 else 'negative'
            relation = 'yes' if -mean_sign in found else 'no' if uniform else 'unresolved'
            assert next(it).split() == ['decision', status, 'opposes_mean', relation]
            cases += 1
    assert not list(it)
    return cases


if __name__ == '__main__':
    records = Path(__file__).with_name('fixed.txt').read_text().splitlines()
    print('PASS', audit(records), 'disk comparisons checked at all subdivision steps')
