"""Cross-check the archived study against the paired report and results text."""
from pathlib import Path
from decimal import Decimal as D

HERE = Path(__file__).resolve().parent


def summary(rows, base):
    assert len(rows) == len(base) == 91
    total = strict = checks = exact = signs = printed = finite = limits = changed = 0
    largest = D(0)
    worst = {}
    unknown = []
    for record, reference in zip(rows[1:], base[1:], strict=True):
        row, old = record.split(), reference.split()
        assert len(row) == 17 and row[:6] == old[:6]
        n, s, p = map(int, row[11:14])
        assert 0 <= s <= n <= 6 and 0 <= p <= n
        exact += n
        signs += s
        printed += p
        gap, error, budget = map(D, row[14:])
        assert 0 <= gap <= budget and 0 <= error <= D('1e-12')
        largest = max(gap, largest)
        key = tuple(row[:2])
        assert worst.setdefault(key, error) == error
        changed += row[5] != row[6]
        finite += ':' in row[5]
        if row[7] == 'yes':
            assert row[5] == row[6]
            limits += ':' in row[5]
        else:
            assert row[7] == 'unresolved'
            unknown.append(' '.join(row[:5]))
        for flag, actual in zip(row[8:11], old[8::3], strict=True):
            assert flag in ('unresolved', actual)
            total += 1
            strict += flag != 'unresolved'
        if row[0] == '8' and row[4] == 'common':
            assert row[9] == ('both_signs' if row[3] == 'table' else 'first')
            checks += 1
    assert len(worst) == 10 and checks == 6
    return (total, strict, exact, signs, printed, finite, limits, changed, largest,
            sorted(worst.items()), unknown)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    counts = summary(*[(HERE/file).read_text(encoding='ascii').splitlines()
                       for file in ('precision.txt', 'results.txt')])
    assert counts[:8] == (270, 270, 216, 0, 0, 28, 28, 0) and not counts[-1]
    assert 0 < counts[8] < D('1.34e-18')
    assert 0 < max(value for _, value in counts[9]) < D('3.61e-16')
    text = (HERE/'Precision.md').read_text(encoding='utf8')
    for phrase in ('216 of 540 exact interval endpoints', 'No endpoint changed sign or printed value',
                   'below 1.34 × 10⁻¹⁸', 'below 3.61 × 10⁻¹⁶', 'all 270 interval decisions',
                   'all 28 finite crossing brackets', 'Both implementations produced identical brackets.'):
        assert text.count(phrase) == 1
    print('PASS exact, sign and print changes, six primary decisions and all crossing tests')
