"""Exposure of an ambiguous target sequence under three lighting queries."""
import numpy as np
from transfer_light import groups, light, MODES

EPS = 1e-10
NAMES = ('simultaneous', 'forward', 'reverse')


def packets(q):
    difference = np.abs(np.diff(light(q), axis=0)[0])
    assert difference.shape == (184, 16, 33)
    lamp = np.arange(33)
    start = np.arange(152)[:, None]
    return np.stack([difference[start+offset, :, lamp].max(axis=(1, 2))
                     for offset in (16, lamp, 32-lamp)])


def report(mode, values, total):
    print(mode, total, len(values), len(values)*152)
    gap = np.stack(values, axis=1)
    active = gap > EPS
    for name, table, mask in zip(NAMES, gap, active, strict=True):
        count = mask.sum(axis=0)
        print(name, mask.sum(), mask.any(axis=1).sum(), f'{table.max():.10f}',
              (mask & ~active[0]).sum(), (~mask & active[0]).sum(), count.min(), count.max())
    d = gap[1]-gap[2]
    print('forward_minus_reverse', (d > EPS).sum(), (d < -EPS).sum(), (abs(d) <= EPS).sum())


if __name__ == '__main__':
    records = list(groups())
    for mode in MODES:
        report(mode, [packets(item[1]) for m, _, item in records if m == mode and item],
               sum(n for m, n, _ in records if m == mode))
