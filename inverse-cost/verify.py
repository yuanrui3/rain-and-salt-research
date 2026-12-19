"""Check an inspected subset by direct integer sums and audit the resampling unit."""
import numpy as np
from compare import SITES, base, prefix, fit, paired, trial, screen, LABELS, MARGINS
from pathlib import Path


def audit_intervals(counts):
    start, pre, post = base.weather()
    table = trial.fit(*trial.training())
    values = screen(start[:, :1], pre, post, SITES, table, False)
    small, dense = values['history 128'], values['history 4096']
    delta = small - dense
    assert delta.shape == (96, 6)
    low, high = np.quantile(counts @ delta / 96, [.025, .975], axis=0)
    average = delta.mean(axis=0)
    np.testing.assert_allclose([average, low, high], paired(small, dense),
                               atol=1e-13, rtol=0)
    rows = Path(__file__).with_name('results.txt').read_text().splitlines()
    first = next(i for i, line in enumerate(rows) if line.startswith('endpoint ')) + 1
    decisions = high < MARGINS
    np.testing.assert_array_equal(decisions, [True, True, False, True, False, True])
    for i, label in enumerate(LABELS):
        row = rows[first+i]
        assert row[:12].strip() == label
        mean, lo, hi, limit, verdict = row[12:].split()
        np.testing.assert_allclose([float(mean), float(lo), float(hi)],
                                   [average[i], low[i], high[i]], atol=5.01e-10, rtol=0)
        assert float(limit) == MARGINS[i] and verdict == str(decisions[i])
    print('PASS six archived intervals from storm counts, both roughness margins missed')


def main():
    start,blocks,_ = base.weather()
    n = 8
    _,query = prefix(start[:n,:1],blocks[:,:n],np.broadcast_to(SITES,(n,16)))
    fits = fit(start[:n,:1],blocks[:,:n],query)
    for k in (128,4096):
        grid = (np.arange(k)+.5)/k
        _,bank = prefix(start[:n,:1],blocks[:,:n],np.broadcast_to(grid,(n,k)))
        for i in range(n):
            for j in range(16):
                for label,t in [('last',-1),('history',0)]:
                    d = bank[i,:,t:].astype('int32')-query[i,j,t:]
                    e = (d*d).sum(axis=(1,2))
                    ties = np.flatnonzero(e==e.min())
                    assert fits[f'{label} {k}'][i,j] == grid[ties[(len(ties)-1)//2]]
    print('PASS 512 direct integer fits, 8 inspected training storms')
    x = np.random.default_rng(39).normal(size=(96,6))
    avg,lo,hi = paired(x,np.zeros_like(x))
    np.testing.assert_allclose(avg,x.mean(0))
    draws = np.random.default_rng(8361).integers(0,96,(5000,96))
    counts = np.asarray([np.bincount(d,minlength=96) for d in draws])
    np.testing.assert_allclose(np.quantile(counts@x/96,[.025,.975],axis=0),
                               [lo,hi],atol=1e-14,rtol=0)
    print('PASS grouped bootstrap consistency against independent count weights')
    audit_intervals(counts)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main()
