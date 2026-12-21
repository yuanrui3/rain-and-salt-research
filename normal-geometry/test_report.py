"""Recompute printed differences and signed interval separation from both paths."""
from pathlib import Path

HERE = Path(__file__).resolve().parent


def check():
    text = (HERE/'Results.md').read_text()
    rows = (HERE/'results.txt').read_text().splitlines()
    assert len(rows) == 26 and rows[-1].startswith('PASS ')
    table = [line for line in text.splitlines() if line.startswith(('| Eight-bit', '| Continuous'))]
    assert len(table) == 4
    it = iter(rows[1:-1])
    for name, label in [('byte', 'Eight-bit'), ('continuous', 'Continuous')]:
        for subset, group in [('all', 'All'), ('omit30', 'Omit 30')]:
            for path in ('direct', 'rotation'):
                def read(arm):
                    f = next(it).split()
                    assert f[:4] == [path, subset, name, arm]
                    return f[4:]
                m = list(map(float, read('main')))
                b = list(map(float, read('both')))
                delta = read('difference')
                ds = [v-u for u, v in zip(m[:3], b[:3], strict=True)]
                gap = max(0., b[3]-m[4])-max(0., m[3]-b[4])
                assert abs(gap) > 1e-12 and min(map(abs, ds)) > 1e-12
                assert delta[3] == ''.join('+' if d > 0 else '-' for d in ds)
                assert delta[4] == ('+' if gap > 0 else '-') == delta[3][-1]
                for d, value in zip(ds, delta[:3], strict=True):
                    assert abs(d-float(value)) < 1e-12
                printed = ' | '.join(f'{v*1e6:+.5f}'.replace('-', '−') for v in ds+[gap])
                assert f'| {label} | {group} | {printed} |' in table, printed
                if (name, subset) == ('byte', 'all'):
                    assert f'{m[2]*1e6:.3f} to {b[2]*1e6:.3f} microradians' in text
    print('PASS both paths, all table entries and primary arc scores')


if __name__ == '__main__':
    check()
