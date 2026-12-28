"""Recover the four paired accuracy rows independently from the sign archive."""
from pathlib import Path
from collections import Counter
from itertools import product

HERE = Path(__file__).resolve().parent


def check(data, text):
    header, *lines = data.splitlines()
    pairs = [''.join(p) for p in product('+-0', repeat=2)]
    assert header.split()[5:] == pairs
    rows = {}
    for line in lines:
        x = line.split()
        key = tuple(x[:5])
        assert len(x) == 14 and key not in rows
        row = dict(zip(pairs, map(int, x[5:]), strict=True))
        assert min(row.values()) >= 0
        rows[key] = row
    assert len(rows) == 12
    totals = {}
    for line in (HERE/'results.txt').read_text().splitlines():
        x = line.split()
        if x[0] == 'class' and x[1].isdigit():
            totals[tuple(x[1:4])] = tuple(map(int, x[4:7]))
    for (s, a, t, b, group), cells in rows.items():
        for index, step, arm in [(0,s,a), (1,t,b)]:
            margin = Counter()
            for key, n in cells.items():
                margin[key[index]] += n
            assert tuple(margin[c] for c in '+-0') == totals[step,arm,group]
    for arm, label in [('WeatherFlag','Weather and order'), ('Combined','Plus arrival frost')]:
        for group, sign in [('positive','+'), ('negative','-')]:
            vals = Counter()
            for pair, n in rows['2',arm,'10',arm,group].items():
                vals[tuple(c == sign for c in pair)] += n
            counts = [str(vals[k]) for k in product([True,False],repeat=2)]
            assert '| ' + ' | '.join([label,group.title(),*counts]) + ' |' in text
    neg = rows['10','WeatherFlag','10','Combined','negative']
    assert neg['--'] == 1 and neg['+-'] == 13
    positives = rows['2','Combined','10','Combined','positive']
    assert positives['--'] == 15 and positives['00'] == 4
    other = rows['2','Combined','10','Combined','unresolved']
    assert (other['++'], other['--'], other['+-']) == (2,1,1)


if __name__ == '__main__':
    data = (HERE/'joint.txt').read_text()
    text = (HERE/'Joint.md').read_text()
    check(data, text)
    for old, new in [('8 0 0 0 14 0 0 0 0','7 1 0 1 13 0 0 0 0'),
                     ('464 | 1 | 2','464 | 2 | 1'), ('++ +-', '+- ++')]:
        assert data.count(old) + text.count(old) == 1
        try:
            check(data.replace(old,new), text.replace(old,new))
        except AssertionError:
            continue
        raise AssertionError('Accepted a corrupted comparison')
    print('PASS matched table, margins, fixed-margin reassignment, transpose and header')
