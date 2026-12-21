"""Trace the report tables, storage claims and primary decision to checked rows."""
from pathlib import Path

HERE = Path(__file__).resolve().parent


def test():
    text = (HERE/'Results.md').read_text()
    rows = [s.split() for s in (HERE/'results.txt').read_text().splitlines()]
    left = next(i for i, row in enumerate(rows) if row[0] == 'reference')
    groups = (rows[:left], rows[left:])
    scores = [{row[0]: row[1:] for row in part if row[0].startswith(('minimum', 'equal', 'uniform'))}
              for part in groups]
    assert all(['six_bits_sufficient', 'False'] in part for part in groups)
    assert scores[0]['minimum1'][6:9] == ['217', '216', '2']
    expected = []
    for key in ['minimum0', 'minimum1', 'minimum2', 'uniform5', 'uniform6', 'uniform7', 'uniform8']:
        channels = []
        widths = set()
        for data in scores:
            row = data[key]
            count = int(row[0])
            widths.add(count)
            channels.extend(f'{float(row[i])*1000:.6f}' for i in (1, 5))
            if key.startswith('minimum'):
                u = data['equal'+key[-1]]
                assert int(u[0]) == count and u[-1][int(key[-1])] == 'Y'
            elif key != 'uniform8':
                assert float(row[1]) < 1/510 < float(row[5])
                if key == 'uniform6':
                    assert float(row[5]) > 1/255
        assert len(widths) == 1
        bits = (count-1).bit_length()
        if key.startswith('minimum'):
            j = int(key[-1])
            budget = ('1/510', '1/255', '2/255')[j]
            n = next((v for v in range(1, 4097) if 1+2*count+(v*bits+7)//8 < v), None)
            line = [budget, count, bits, *channels, 1+2*count, f'{n:,}' if n else 'Never']
        else:
            line = [bits, count, *channels]
        expected.append('| '+' | '.join(map(str, line))+' |')
    actual = [s for s in text.splitlines() if s.startswith('| ') and s[2].isdigit()]
    assert actual == expected, [(a,b) for a,b in zip(actual,expected) if a != b]
    print('PASS seven table rows, roughness witness and primary rejection')


if __name__ == '__main__':
    test()
