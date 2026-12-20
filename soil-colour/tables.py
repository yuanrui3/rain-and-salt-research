"""Present the two prespecified tables and verify nesting of the four groupings."""
from pathlib import Path
from decimal import Decimal

NAMES = [('constant','One shape'), ('integer','Whole percentage point'),
         ('reported','Reported moisture'), ('joint','Moisture and temperature')]


def tables(report, n=679):
    lines = iter(report.splitlines()[2:])
    coverage = ['| State | Groups | Repeated groups | Records in repeats | Largest group | Minimum tolerance (%) |',
                '|---|---:|---:|---:|---:|---:|']
    mismatch = ['| State | 1% | 5% | 10% | Triangle only at 1%, 5%, 10% |',
                '|---|---:|---:|---:|---:|']
    def pct(k):
        return f'{Decimal(k)/10000:.4f}'
    previous = [n,n,n]
    prev_count, prev_reps = 0,n
    for tag, label in NAMES:
        key,total,multiple,occupied,maxsize,low,high = next(lines).split()
        assert key == tag and prev_count <= int(total) <= n
        assert int(occupied) == n-int(total)+int(multiple) <= prev_reps
        assert int(occupied) >= 2*int(multiple)
        assert 1 <= int(maxsize) <= max(1,int(occupied))
        prev_count, prev_reps = int(total),int(occupied)
        if low == 'none':
            assert int(high) == 0
            bracket = '0'
        else:
            assert int(low)+1 == int(high)
            bracket = f'({pct(low)}, {pct(high)}]'
        coverage.append(f'| {label} | {total} | {multiple} | {occupied} | {maxsize} | {bracket} |')
        counts, triangle = [], []
        prior = (n,n)
        for slot,expected in enumerate((1,5,10)):
            tol,fail,rows,tri,subset = map(int,next(lines).split())
            assert expected == tol and 0 <= tri <= fail <= min(int(multiple),prior[0])
            assert 2*fail <= rows <= min(int(occupied),prior[1],previous[slot])
            assert 2*tri <= subset <= rows and (tri == 0) == (subset == 0)
            assert (fail == 0) == (rows == 0) == (int(high) <= 10000*tol)
            counts.append(f'{fail} ({rows})')
            triangle.append(f'{tri} ({subset})')
            prior = fail,rows
            previous[slot] = rows
            if tol == 5:
                primary = 'uninformative' if not int(multiple) else ('incompatible' if fail else 'fits')
        if key == 'reported':
            assert next(lines) == 'primary '+primary
        mismatch.append('| '+' | '.join([label,*counts,', '.join(triangle)])+' |')
    assert next(lines,None) is None
    return '\n'.join(coverage), '\n'.join(mismatch)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    folder = Path(__file__).resolve().parent
    text = (folder/'Results.md').read_text(encoding='utf8')
    for table in tables((folder/'results.txt').read_text(encoding='ascii')):
        assert text.count(table) == 1
    print('PASS state counts, nested failures, boundary intervals and both tables')
