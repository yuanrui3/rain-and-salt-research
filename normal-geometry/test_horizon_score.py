"""Synthetic checks for the entire paired hemispherical scoring pipeline."""
from contextlib import redirect_stdout
from io import StringIO
import numpy as np
from horizon_check import checked_energy, polygon_scores
from horizon_score import checked_site, decide, evaluate, filters, show
from horizon_report import report


def check():
    assert decide(-1e-12, -1e-12) == decide(1e-12, 1e-12) == 'unresolved'
    assert decide(-2e-12, -2e-12) == 'win'
    assert decide(2e-12, 2e-12) == 'loss'
    assert list(filters(5))[0][4] == (14, 196/256)
    assert list(filters(0))[-1] == [(206, 1)]
    z = (0., 0., 1.)
    thin = ([z, (1e-12, 0., 1.)], [1., -1.])
    for method in (True, False):
        a, b = checked_energy(thin, method)
        assert abs(a-1e-24/3) < 1e-37 and abs(a-b) < 1e-34
    assert max(map(abs, polygon_scores(thin))) < 1e-13
    checked_site(thin, thin)
    # Preserve 36 distinct weighted terms across each footprint.
    from horizon_score import field
    rng = np.random.default_rng(33180)
    def slopes():
        return np.dstack((rng.normal(0, .03, (2,221,2)), np.ones((2,221))))
    invented = slopes()
    decoded = invented + .001*slopes()
    changed = decoded.copy()
    changed[1,:,0] += .0002
    for sites in list(filters(5))[:4]:
        row, audit = checked_site(field(invented, decoded, sites),
                                  field(invented, changed, sites))
        assert row[0][1] > 0 and audit[0][2] > 0
    # Put the same four corners at every site, with canceling linear part.
    ref = np.empty((2,221,3))
    ref[0], ref[1] = (.60,.48,.64), (-.60,.48,.64)
    alternate = ref.copy()
    alternate[:,:,1] *= -1
    logs = [StringIO() for _ in range(3)]
    for width in (5, 0):
        win = evaluate(ref, ref, alternate, width)
        loss = evaluate(ref, alternate, ref, width)
        tied = evaluate(ref, alternate, alternate, width)
        assert win[-1] == ['win']*7 and loss[-1] == ['loss']*7
        assert tied[-1] == ['unresolved']*7
        assert abs(win[0][0]+loss[0][0]) < 1e-14
        assert round(loss[0][0], 6) == .084560
        for text, row in zip(logs, (win, loss, tied), strict=True):
            with redirect_stdout(text):
                show(width, row)
    for text, key in zip(logs, ('passed the primary', 'indicated a loss', 'left the comparison unresolved'), strict=True):
        raw = text.getvalue()
        assert key in report(raw)
        for bad in [raw+'extra', raw.replace('energy 5 X', 'energy 5 U'),
                    raw.replace('axis 0 -x', 'axis 0 +x'), raw.replace('axis 5 +x', 'axis 0 +x')]:
            try:
                report(bad)
            except ValueError:
                continue
            raise AssertionError('bad archive accepted')
    # Perturb a single noncentral normal. Four off-axis neighbours and
    # four diagonals must contribute their own squared filter weights.
    local = ref.copy()
    local[0,106] = z
    point = evaluate(ref, local, ref, 0)
    smooth = evaluate(ref, local, ref, 5)
    np.testing.assert_allclose(smooth[1], point[1]*(198/256)**2, rtol=0, atol=1e-14)
    assert point[0][0] > 0
    print('PASS horizon pipeline, shrinking angle, repeated codes and filter weights')


if __name__ == '__main__':
    check()
