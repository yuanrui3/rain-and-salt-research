"""Verify the report from the original witnesses by integer cross-products."""
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent


def parts(s):
    n, _, d = s.partition('/')
    assert int(d or '1') > 0
    return int(n), int(d or '1')


def witness_size(row):
    # Reconstruct the diameter directly from the two maximizing histories.
    t, k = parts(row[9])
    u, j = parts(row[10])
    a, b = abs(t*j-u*k), k*j
    c, d = parts(row[4])
    assert a*d == b*c and 0 <= a <= b
    return a, b


def independent(left, right):
    n, d = left
    m, k = right
    x, y = n*k, m*d
    if x == y or 2*max(x,y) < 3*min(x,y):
        return 'unresolved'
    return 'smaller' if x < y else 'larger'


def audit(report, witnesses, previous):
    sizes = {}
    for line in witnesses:
        row = line.split()
        if row[0] == 'case':
            key = tuple(row[1:4])
            assert key not in sizes
            sizes[key] = witness_size(row)
    original = {}
    for line in previous:
        row = line.split()
        if row[0] == 'comparison':
            key = tuple(row[1:5])
            assert key not in original
            original[key] = row[-1]
    assert len(original) == 312 and len(sizes) == 260
    checked = set()
    cells = Counter()
    missing = {}
    summaries, locations = {}, {}
    for line in report:
        kind,*r = line.split()
        if kind == 'count':
            a,b,n = r
            assert (a,b) not in summaries and int(n) > 0
            summaries[a,b] = int(n)
        elif kind == 'open':
            e,a,b,xs = r
            assert (e,a,b) not in locations
            locations[e,a,b] = list(map(int,xs.split(',')))
        else:
            assert kind == 'case'
            e,x,a,b,old,new,tag = r
            key = e,x,a,b
            assert old == original[key] and key not in checked
            checked.add(key)
            l, h = sizes[e,x,a], sizes[e,x,b]
            assert new == independent(l,h)
            if old == 'unresolved':
                if new == 'unresolved':
                    assert tag == 'open'
                    missing.setdefault((e,a,b),[]).append(int(x))
                else:
                    assert tag == ('positive' if l[0] and h[0] else 'zero')
                cells[tag,new] += 1
            else:
                assert new == 'unresolved' or old == new
                assert tag == ('original' if new == 'unresolved' else 'agrees')
                cells[tag,old] += 1
    assert checked == set(original) and dict(cells) == summaries
    assert {k:sorted(v) for k,v in missing.items()} == locations


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    def read(name):
        return (HERE/name).read_text().splitlines()
    audit(read('slope.txt'),read('position.txt'),read('risk.txt'))
    print('PASS 260 witness diameters, 312 comparisons and all residual locations')
