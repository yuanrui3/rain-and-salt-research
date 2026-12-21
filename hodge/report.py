"""Audit the printed record independently of the renderer and stream reader."""
from decimal import Decimal as D
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
SAMPLES = list(product((2, 3, 7, 8, 10, 12, 13, 14, 16),
                       ('analytic', 'table', 'neural'), ('out', 'in')))
LABELS = ('Zero', 'Limit', 'Direct', 'Cosine', 'Split', 'Height')


def parse(text):
    lines = text.splitlines()
    assert len(lines) == 2+7*len(SAMPLES)
    result = {}
    for i, key in enumerate(SAMPLES):
        start = 2+7*i
        t, mat, edge, share, a, b, c = lines[start].split()
        assert (int(t), mat, edge) == key
        rows = {}
        for j, label in enumerate(LABELS, 1):
            name, size, p, q = lines[start+j].split()
            assert label == name and size == ('-' if j <= 2 else '197' if j == 6 else '214')
            assert D(p) >= 0 and D(q) >= 0
            rows[label] = D(p), D(q)
        def rms(name):
            return rows[name][0]
        def judge(left, right):
            gap = rms(left)-rms(right)
            if not gap:
                return 'tie'
            # Each stored number has at most half a last-place error.
            assert abs(gap) > D('2e-12')
            return 'higher' if gap > 0 else 'lower'
        assert (a,b,c) == (judge('Limit','Direct'), judge('Split','Direct'),
                           judge('Split','Cosine'))
        if int(t) in (2, 14, 16):
            assert share == 'NA' and not any(x for pair in rows.values() for x in pair)
        else:
            assert 0 <= D(share) <= 1 and rms('Zero') > 0
            assert rms('Height') >= rms('Limit')
            lo = max(0, rms('Limit')-D('5e-13'))/(rms('Zero')+D('5e-13'))
            hi = (rms('Limit')+D('5e-13'))/(rms('Zero')-D('5e-13'))
            assert lo**2-D('5e-10') <= D(share) <= hi**2+D('5e-10')
        result[key] = (share, rows, (a, b, c))
    return result


def table(result):
    for time in (12, 8):
        for edge in ('out','in'):
            share, rows, _ = result[time,'analytic',edge]
            values = ' | '.join(f'{1000*p:.4f} / {1000*q:.4f}' for p, q in rows.values())
            yield f'| {time} s | {edge} | {100*D(share):.2f}% | {values} |'


def run():
    text = (HERE/'scores.txt').read_text()
    data = parse(text)
    for row in table(data):
        print(row)
    for key, (share, rows, decisions) in data.items():
        if share != 'NA':
            print(*key, share, *decisions)
    # Mutate one field in each record. Includes every null row.
    for i in range(len(SAMPLES)):
        lines = text.splitlines()
        at = 2+i*7
        fields = lines[at].split()
        fields[4+i%3] = 'tie' if fields[4+i%3] != 'tie' else 'higher'
        lines[at] = ' '.join(fields)
        try:
            parse('\n'.join(lines))
        except AssertionError:
            continue
        raise AssertionError('bad decision accepted')
    print('PASS 54 groups and 54 altered decisions')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run()
