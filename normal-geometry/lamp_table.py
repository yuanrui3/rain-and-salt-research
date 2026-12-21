"""Audit printed lamp scores and generate the manuscript table."""
from decimal import Decimal as D
from pathlib import Path


def table(lines):
    it = iter(lines)
    assert next(it) == 'path subset frost arm chord linear clamped'
    output = []
    for frost, label in [('byte', 'Eight-bit'), ('continuous', 'Continuous')]:
        for group, name in [('all', 'All'), ('omit30', 'Omit 30')]:
            scores = []
            for path in ('projection', 'bisectors'):
                values = []
                for arm in ('main', 'both', 'difference'):
                    fields = next(it).split()
                    assert fields[:4] == [path, group, frost, arm]
                    assert len(fields) == (8 if arm == 'difference' else 7)
                    chord, linear, clamped = map(D, fields[4:7])
                    assert abs(chord-D(3).sqrt()*linear) < D('1e-15')
                    if arm != 'difference':
                        assert min(chord, linear, clamped) >= 0
                    values.append((chord, linear, clamped))
                for low, high, delta in zip(*values):
                    assert abs((high-low)-delta) < D('1e-15')
                decision = fields[7]
                assert decision == ('increase' if clamped > D('1e-10') else
                                    'decrease' if clamped < D('-1e-10') else 'tie')
                scores.append((values, decision))
            assert scores[0][1] == scores[1][1]
            for left, right in zip(scores[0][0][:2], scores[1][0][:2]):
                assert all(abs(a-b) <= D('1e-11') for a, b in zip(left, right))
            (low, high, delta), choice = scores[0]
            values = (low[2], high[2], delta[2], delta[1])
            nums = ' | '.join(f'{v*10**6:.5f}'.replace('-', '−') for v in values)
            output.append(f'| {label} | {name} | {nums} | {choice} |')
    trailer = next(it).split()
    assert trailer[:3] == ['negative', 'roundoff', 'count']
    count = int(trailer[3])
    assert count >= 0
    for _ in range(count):
        item = next(it).split()
        assert item[0] == 'roundoff' and D('-1e-30') <= D(item[-1]) < 0
    assert next(it).startswith('PASS ') and not list(it)
    return output, count


if __name__ == '__main__':
    rows, count = table(Path(__file__).with_name('lamp.txt').read_text().splitlines())
    print(*rows, sep='\n')
    print('Negative roundoff values:', count)
