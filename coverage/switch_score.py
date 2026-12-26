"""Exhaustive switches for the known exception. Other pairs stay unchanged."""
from pathlib import Path
from switch_check import scalar_normal
import numpy as np
from switches import CHOICES, CELLS, summarize
from pair_metrics import drift


def title(s):
    return ', '.join(CELLS[i] for i in sorted(s)) or 'none'


def run():
    import measure
    from independent import inputs, shader
    ref, codes, _, cases = measure.measure()
    reference = inputs(ref)[2]
    old = Path(__file__).with_name('Results.md').read_text()
    results = {}
    for mode in ('neural','analytic'):
        scores, unchanged = {}, set(range(4))
        for arm in ('main','both'):
            state, pc, frost, rows = cases[arm]
            _, packed, predicted = inputs(state)
            unchanged &= set(np.flatnonzero(predicted[0] == reference[0]))
            for subset in CHOICES:
                hybrid = codes.copy()
                gate = reference.copy()
                for j in subset:
                    hybrid[0,j] = pc[0,j]
                    gate[0,j] = predicted[0,j]
                material, mask = measure.render(frost, hybrid, mode)
                np.testing.assert_allclose(mask[0],gate[0],rtol=0,atol=1e-12)
                value = drift(material[:1,:,:,:3])[0][0]
                # Independent shader, with schedule differences taken first.
                check = scalar_normal(shader(packed/255, gate, mode))
                assert abs(value-check) <= 1e-12
                scores[arm,subset] = (value,check)
                if len(subset) in (0,4):
                    source = 'predicted' if subset else 'reference'
                    original = rows[mode,source][0][:1,:,:,:3]
                    assert abs(value-drift(original)[0][0]) <= 1e-12
        margins = {}
        for s in CHOICES:
            hi, lo = scores['both',s], scores['main',s]
            margins[s] = hi[0]-lo[0]
            other = hi[1]-lo[1]
            assert abs(margins[s]-other) <= 1e-12
            for bound in (-1e-9,1e-9):
                assert np.sign(margins[s]-bound) == np.sign(other-bound)
        for j in unchanged:
            for s in CHOICES:
                assert margins[s] == margins[s | {j}]
        ends = ' to '.join(f'{margins[s]*1e6:+.2f}' for s in (CHOICES[0],CHOICES[-1]))
        assert ends in old
        results[mode] = margins
    return results


def report(results):
    print('# Which cells suffice for the observed normal reversal?')
    print()
    print('For the [selected pair](SwitchPlan.md), each listed cell receives predicted '
          'coverage in both fits. Other cells retain reference coverage. Entries give '
          'higher minus lower normal drift in millionths. Negative margins below '
          '−0.001 in these units count as reversals.')
    print()
    print('| Predicted coverage | Neural | Analytic |')
    print('|---|---:|---:|')
    for s in CHOICES:
        print(f'| {title(s)} | ' + ' | '.join(f'{results[m][s]*1e6:+.8f}'
                                               for m in ('neural','analytic')) + ' |')
    for mode, margins in results.items():
        counts, minimal, required, lost = summarize(margins)
        print()
        print('## ' + mode.capitalize() + ' material')
        print()
        print(f'{counts[0]} reversals, {counts[1]} ties and {counts[2]} positive margins.')
        print()
        print('Minimal reversing sets')
        print()
        for s in minimal:
            print('- ' + title(s))
        print()
        print('Cells in every reversal — ' + title(required) + '.')
        print()
        print(f'Adding one predicted cell removed a reversal on {len(lost)} directed edges.')
        for s, j in lost:
            print(f'- {title(s)} → {title(s | {j})}')
    print()
    print('These switches describe one previously identified synthetic exception. '
          'Hybrid inputs need not occur in a simulation. '
          'Run `python coverage/switch_score.py` to reproduce the calculation.')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    report(run())
