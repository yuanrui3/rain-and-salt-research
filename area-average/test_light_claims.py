"""Tie the two lighting tables and appendix to the same lamp and error records."""
from fractions import Fraction as F
from pathlib import Path

from verify_joint import read
from verify_midpoint import groups
from verify_storm import parse

HERE = Path(__file__).resolve().parent
LABELS = {'plane': 'Planar 2–8', 'outside': 'Off-plane 9, 10, 12',
          'plane_full': 'All planar', 'outside_full': 'All off-plane'}


def check(article, report, joint, lamps):
    scores = parse(lamps)
    sets = groups(scores)
    records = read(joint)
    appendix = article.split('## B. Sensitivity')[1].split('## C.')[0]
    assert len(sets['plane']) == 7 and len(sets['outside']) == 3
    assert 'Ten of twelve lamps individually showed more light-response drift' in appendix
    assert ('Every fixed mixture of the seven agreeing planar directions and every fixed '
            'mixture of the three agreeing off-plane directions still gave more drift.') in appendix
    assert 'the higher weight gave smaller error against the fixed target.' in appendix
    assert 'retrospective subsets of synthetic lamps.' in appendix
    assert ('scoring each lamp separately favoured the lower weight. Combining the signals '
            'first favoured the higher weight. The eight planar lamps favoured the lower '
            'weight either way.') in appendix
    assert 'This comparison uses all lamps in each group' in appendix

    def table(label, values):
        cells = [f'{float(v*10**9):+.3f}'.replace('-', '−') for v in values]
        return '| ' + ' | '.join([label] + cells) + ' |'

    drift, accuracy, decreases, increases = [], [], [], []
    for name, label in LABELS.items():
        header, = [r.split() for r in joint.splitlines() if r.startswith(name + ' ')]
        assert tuple(map(int, header[1].split(','))) == sets[name]
        data = records[name][0]
        low, high, uniform = (data[i] for i in ('min', 'max', 'uniform'))
        assert high[0] > 0 and uniform[0] > 0 and uniform[1] > 0
        if name.endswith('_full'):
            assert low[0] < 0
        else:
            assert low[0] > 0 and low[2] < 0 < high[2]
            decreases.append(f'{float(-low[2]*10**9):.3f}')
            increases.append(f'{float(high[2]*10**9):.3f}')
        drift.append(table(label, [low[0], high[0], uniform[0], uniform[1]]))

        def loss(method, lamp):
            return F(scores['packed', 'all', method, 'resolved', str(lamp)][1])**2

        losses = [loss('both', i) - loss('main', i) for i in sets[name]]
        assert min(losses) < 0 < max(losses)
        separate = sum(losses) / len(losses)
        timing = uniform[0] / 4
        total = uniform[2]
        assert separate > 0 and total - timing < 0
        assert total < 0 if name.startswith('outside') else total > 0
        accuracy.append(table(label, [separate, total - timing, timing, total]))

    lines = [s for s in report.splitlines() if s.startswith('| ') and not s.startswith('| Lamps')]
    assert lines == drift + accuracy
    assert ('At the two primary minima, mean squared contrast error **fell** by '
            + ' and '.join(decreases) + ' in the same units even as drift increased.') in report
    assert 'At the two primary maxima it rose by ' + ' and '.join(increases) + '.' in report
    assert 'Only in the two off-plane rows did this improvement outweigh' in report


def run():
    files = ['../Appendices.md', 'JointResults.md', 'joint.txt', 'storm.txt']
    docs = [(HERE / f).read_text() for f in files]
    check(*docs)
    changes = [
        (0, 'Ten of twelve', 'All twelve'),
        (0, 'three agreeing', 'four agreeing'),
        (0, 'smaller error against', 'larger error against'),
        (0, 'retrospective subsets', 'independent subsets'),
        (0, 'signals first favoured the higher', 'signals first favoured the lower'),
        (0, 'uses all lamps', 'uses selected lamps'),
        (1, 'All off-plane | −1.751', 'All planar | −1.751'),
        (1, '14.732', '14.731'),
        (1, '304.033', '304.034'),
        (1, '−15.909', '+15.909'),
        (1, '+55.869', '+55.868'),
        (1, '−31.416', '−31.415'),
        (1, 'contrast error **fell**', 'contrast error **rose**'),
        (1, 'Only in the two off-plane', 'Only in the two planar'),
        (2, 'outside 9,10,12', 'outside 9,10,11'),
        (2, 'witness plane min', 'witness plane max'),
        (3, 'score packed all main resolved 11 ', 'score packed all main resolved 10 '),
    ]
    for index, a, b in changes:
        bad = docs.copy()
        assert bad[index].count(a) == 1, a
        bad[index] = bad[index].replace(a, b)
        try:
            check(*bad)
        except AssertionError:
            continue
        raise AssertionError(a)
    # Exchange low/high errors, keeping exact subtraction consistent. The
    # algebra still holds, but the direction in the text is now wrong.
    rows = docs[2].splitlines()
    i, = [i for i, s in enumerate(rows) if s.startswith('witness plane min ')]
    values = rows[i].split()
    values[11] = str(-F(values[11]))
    values[12], values[13] = values[13], values[12]
    rows[i] = ' '.join(values)
    altered = '\n'.join(rows)
    read(altered)
    try:
        check(docs[0], docs[1], altered, docs[3])
    except AssertionError:
        print(f'PASS lighting claims and {len(changes) + 1} rejected changes')
    else:
        raise AssertionError('exchanged errors')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
