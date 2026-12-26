"""Apply the fixed pair comparison to the original coverage replay."""
from pathlib import Path
import numpy as np
from pair_metrics import drift, transitions


def archive():
    lines = Path(__file__).with_name('results.txt').read_text().splitlines()
    values = {tuple(r[1:5]): float(r[5]) for r in map(str.split, lines) if r[:1] == ['score']}
    assert len(values) == 24
    return values


def evaluate():
    import measure as m
    from independent import verify
    pooled = archive()
    replay = m.measure()
    cases = replay[3]
    before = {arm: case[0].copy() for arm, case in cases.items()}
    verify(replay, m.report(replay))
    tables = {}
    for mode in m.MODES:
        for channel, col in m.FIELDS.items():
            values = {}
            for arm in m.ARMS:
                rows = cases[arm][3]
                for source in m.SOURCES:
                    output, mask = rows[mode, source]
                    assert output.shape == (164, 4, 16, 4)
                    assert mask.shape == (164, 4)
                    scores = np.array(drift(output[...,col]))
                    assert scores.shape == (2, 164)
                    expected = pooled[arm,mode,channel,source]
                    np.testing.assert_allclose(np.sqrt(np.mean(scores**2, axis=1)),
                                               expected, rtol=0, atol=1e-10)
                    if arm == 'coarse':
                        assert np.all(scores == 0)
                    values[arm,source] = scores
                fixed = np.all(rows[mode,'reference'][1] == rows[mode,'predicted'][1], axis=1)
                np.testing.assert_array_equal(values[arm,'reference'][:,fixed],
                                              values[arm,'predicted'][:,fixed])
            ref, pred = [values['both',s] - values['main',s] for s in ('reference','predicted')]
            matrix, flips = transitions(ref[0], pred[0])
            direct = np.zeros((3,3), dtype=int)
            strict = set()
            def sign(x):
                return 0 if x < -1e-9 else 2 if x > 1e-9 else 1
            for i, (a,b) in enumerate(zip(ref[1], pred[1])):
                assert (sign(a),sign(b)) == (sign(ref[0,i]),sign(pred[0,i]))
                direct[sign(a),sign(b)] += 1
                if (a < -1e-9 and b > 1e-9) or (b < -1e-9 and a > 1e-9):
                    strict.add(i)
            np.testing.assert_array_equal(matrix,direct)
            assert flips == strict and matrix.sum() == 164
            tables[mode,channel] = matrix, flips
    for arm, state in before.items():
        np.testing.assert_array_equal(state, cases[arm][0])
    return tables


def report(tables):
    print('# Does predicted coverage reverse the ranking on individual storms?')
    print()
    print('The [plan](PairPlan.md) compares higher and lower penalty weights. '
          'Better means smaller drift at the higher weight. Rows use reference '
          'coverage and columns use predicted coverage. Each channel includes all '
          '164 synthetic pairs. The absolute tie tolerance is 1e−9.')
    for mode in ('neural','analytic'):
        print()
        print('## ' + mode.capitalize() + ' material')
        print()
        a, b = (tables[mode,k][1] for k in ('rough','normal'))
        print(f'Strict reversals on at least one channel occurred in **{len(a | b)} of 164 pairs**. '
              f'Roughness reversed in {len(a)}, normals in {len(b)}, and both in {len(a & b)}.')
        print()
        print('| Channel | Reference | Better | Tie | Worse |')
        print('|---|---|---:|---:|---:|')
        for field in ('rough','normal'):
            matrix = tables[mode,field][0]
            for label, row in zip(('Better','Tie','Worse'),matrix):
                print(f'| {field} | {label} | ' + ' | '.join(map(str,row)) + ' |')
    print()
    print('Each set of pair scores recovered its [pooled drift](Results.md). '
          'The coarse control had zero drift. These comparisons reuse previously '
          'inspected storms and cannot establish visible differences or population rates.')
    print()
    print('Run `python coverage/pair_score.py` to reproduce the tables.')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    report(evaluate())
