"""Repeat every deletion through the original four-fold pipeline."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

import numpy as np
import refit


def verify():
    x, folds, ref, _, _, _ = refit.baseline()
    rows = Path(__file__).with_name('scores.txt').read_text(encoding='ascii').splitlines()[1:]
    assert len(rows) == 820
    for j in range(164):
        # Fit all six original objectives from compacted inputs and surviving labels.
        hold = np.delete(np.arange(164), j)
        with redirect_stdout(StringIO()):
            arms = refit.study.crossfit(x[hold], folds[hold], ref[hold])
        values = [refit.separate(arms[a], ref[hold]) for a in ('main','both')]
        for k in range(5):
            p = rows[j*5+k].split()
            assert (int(p[0]), p[2]) == (j, refit.NAMES[k])
            np.testing.assert_allclose(np.array(p[9:11], float),
                                       [y[k] for y in values], rtol=0, atol=1.01e-9)
            assert refit.sign(values[1][k]-values[0][k]) == p[15]
    print('PASS all 164 subset cross-fits with six arms, 820 comparisons and 1640 RMS values')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    verify()
