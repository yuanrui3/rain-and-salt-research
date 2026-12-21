"""Exercise the complete archive and scoring path on invented normals."""
from itertools import product
import numpy as np
import pair_score as score
import pair_decisions as decision
import pair_audit as audit


def refuse(fun, *args):
    try:
        fun(*args)
    except (AssertionError, ValueError):
        return
    raise AssertionError('accepted an invalid archive')


def invented():
    rng = np.random.default_rng(108)
    xy = rng.normal(size=(2, 221, 2))
    xy[:, 0] = 0
    for i, (t, m) in enumerate(product(score.TIMES, score.MATERIALS)):
        u = xy*((i % 7)/10)
        z = np.full((2, 221, 1), .1 if i == 17 else 1.)
        v = np.concatenate((u, z), axis=2)
        v /= np.linalg.norm(v, axis=2, keepdims=True)
        if i % 4 == 0:
            v[1] = v[0]
        yield t, m, v


def controls():
    key = decision.PRIMARY
    arc = key+('Arc',)
    linear = key+('Linear',)
    baseline = {linear: (0., 0.)}
    for error, tag in [((1e-12,-1e-12), 'TT'), ((0., -1.1e-12), 'TW'),
                       ((2e-12,-2e-12), 'LW'), ((2e-12, 0.), 'LT'), (None,'XX')]:
        assert decision.signs({**baseline, arc: error}, key, 'Arc','Linear') == tag
    case = np.broadcast_to([0., 0., 1.], (2, 221, 3))
    assert score.row(-case, 'Arc', 'Direct', False) == '0 encode - - - - - -'
    for new in ([], [(1, 'x', case)]*2):
        refuse(list, score.rows(new))


def main():
    controls()
    records = list(invented())
    lines = list(score.rows(records))
    assert len(lines) == 811
    data = decision.parse(lines)
    summary = list(decision.report(data))
    certain = audit.scores(records, lines)
    audit.decisions(certain, summary)
    assert any(' down ' in s for s in lines)
    assert any(x is None for x in certain.values())
    assert any(k[-1] == 'Arc' and v is not None and v[1] > 0 for k, v in data.items())
    refuse(decision.parse, lines[:200]+lines[201:])
    refuse(decision.parse, lines+[lines[1]])
    for ix, value in ((0,'999'), (1,'missing'), (2,'new'), (3,'both'), (4,'mixed'),
                      (5,'475'), (6,'unknown'), (7,'1'), (8,'0.01'), (9,'1.1'),
                      (10,'0.003'), (11,'nan'), (12,'1.0')):
        parts = lines[1].split()
        parts[ix] = value
        refuse(decision.parse, [lines[0], ' '.join(parts), *lines[2:]])
    for status, cost in [('encode', '0'), ('decode', '476')]:
        changed = [s if not s.startswith('12 analytic Split out Arc ') else
                   '12 analytic Split out Arc '+cost+' '+status+' - - - - - -' for s in lines]
        altered = list(decision.report(decision.parse(changed)))
        assert altered[0].endswith('fail') and altered[2].endswith('XX - -')
    for i, j in ((0,3),(2,4),(2,6),(10,5),(13,5),(18,9)):
        altered = list(summary)
        chunk = altered[i].split()
        chunk[j] = '999'
        altered[i] = ' '.join(chunk)
        refuse(audit.decisions, certain, altered)
    print('PASS 810 invented rows, 120 independent counts, 15 bad archives and six edits')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main()
