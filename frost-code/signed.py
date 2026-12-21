"""Frozen follow-up. Run test_signed.py first and see SignedPlan.md."""
from pathlib import Path
import sys
import numpy as np
from audit import residuals, reconstruct
from bounds import analysis, close, verify_pairs, decide, LIMIT

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'shelter'))
import check as surface


def evaluate(mode):
    masks = (0., .25, .5, .75, 1.)
    f = np.arange(218)/255.
    fields = np.stack([surface.material(f, np.full_like(f, g), mode) for g in masks])
    corr = residuals(mode)
    independent = np.stack([reconstruct(corr, g) for g in masks])
    close(fields, independent)
    first = analysis(fields[-1])
    other = analysis(independent[-1], True)
    for x, y in zip(first[:-1], other[:-1], strict=True):
        close(x, y)
    largest = verify_pairs(fields, independent, first)
    print(mode, 'even_min rough_span twice_normal')
    for label, data in [('original', first), ('independent', other)]:
        print(label, *(f'{v:.11e}' for v in data[4]))
        for item, witness in zip(('even', 'rough', 'normal'), data[5], strict=True):
            print(item, *witness)
    print('sampled_normal', format(largest, '.11e'))
    assert decide(first[4]) == decide(other[4])
    lower, upper = decide(first[4])
    print('lower109', lower, 'upper109', upper, 'exact109', lower and upper)


if __name__ == '__main__':
    print('target', format(LIMIT, '.11e'))
    for mode in ('neural', 'reference'):
        evaluate(mode)
