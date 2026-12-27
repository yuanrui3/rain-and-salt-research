"""Independent signed differences and integer magnitudes through the checker."""
from fractions import Fraction as F
from copy import deepcopy
from pathlib import Path
import selection_boundary as b

p = b.p
pair = p.pair


def verify():
    checker = pair.m
    masks = {mode: set(rows) for mode, _, rows, _ in p.runs()}
    masks['intersection'] = masks['patch'] & masks['pooled']
    masks['all'] = set(range(-8, 9))
    for mode, root in [('patch',13), ('pooled',10), ('intersection',13), ('all',9)]:
        keys = masks[mode]
        assert b.crossings(keys) == [0,root]
        text = Path(__file__).with_name('SelectionBoundary.md').read_text()
        low = min(abs(j) for j in keys if j)
        values = (mode.title(),len(keys),f'{low} through 8',root,b.delta(keys,6),b.delta(keys,11))
        assert '| ' + ' | '.join(str(x).replace('-', '−') for x in values) + ' |' in text
        for m in [F(i,8) for i in range(129)] + [F(10000)]:
            errors = [abs(-j - (m if j < 0 else -m if j > 0 else 0)) for j in keys]
            diff = (sum(errors,F()) - sum(map(abs,keys))) / len(keys)
            assert b.delta(keys,m) == diff
            assert (diff == 0) == (m in (0,root))
            assert (diff < 0) == (0 < m < root)
    assert b.crossings([1,2,8]) == [0,6]
    assert b.crossings([-1,1,2]) == [0,F(8,3)]
    for mode in p.patches.MODES:
        _, cal, _ = p.patches.compute(*p.patches.streams(),mode)
        records = []
        for j in p.GRID:
            arms = (pair.branch(False), pair.branch(True))
            arms[1]['signals']['shared']['light'] = .25-j*p.U
            ref = checker.reference(*arms,2,cal)
            records.append((j,ref,pair.candidate(arms)))
        baseline = None
        for m in range(17):
            errors = {}
            for j,ref,source in records:
                pred = deepcopy(source)
                pred['shared'][1]['material']['light'] = .25-m*p.U*((j>0)-(j<0))
                row = checker.score(ref,pred)
                assert row['complete'] and row['eligible']==row['scored']
                if row['eligible']:
                    assert row['mae'][:3] == (0.,0.,0.)
                    errors[j] = F(row['mae'][3]/p.U)
                else:
                    assert row['mae'] is None
            assert errors.keys() == masks[mode]
            if not errors:
                assert b.delta(errors,m) is None and b.crossings(errors) is None
                continue
            average = sum(errors.values())/len(errors)
            if m == 0:
                baseline = average
            assert average-baseline == b.delta(errors,m)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
    b.report()
