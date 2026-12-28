"""Trace the original sample, then replay selected histories and material ties."""
from pathlib import Path
from unittest.mock import patch
import numpy as np
import patch_storm as storm

HERE = Path(__file__).resolve().parent
pond = storm.study.obs.pond
modes = ('reference', 'neural')


def sample():
    generate = pond.generate

    def guard(partition):
        assert partition == 'train'
        return generate(partition)

    with patch.object(pond, 'generate', side_effect=guard) as calls:
        expected, gate, code = storm.source()
    calls.assert_called_once_with('train')
    z, events = guard('train')
    assert events.shape == (1024, 5, 11)
    assert np.array_equal(z[::2], z[1::2])
    assert np.array_equal(events[::2], events[1::2][:, [0, 2, 1, 3, 4]])
    assert (events[::2, 1, 8] > 0).all() and (events[::2, 2, 8] == 0).all()
    t = events[:, 3, 2]
    take = (t >= 1440) & (t < 3600)
    seconds, counts = np.unique(t[::2][take[::2]], return_counts=True)
    assert seconds.tolist() == [1440, 1920, 2400, 2880, 3360]
    assert counts.tolist() == [38, 33, 43, 25, 25]
    for j in range(4):
        z = pond.advance(z, events[:, j], 10)
    assert np.array_equal(expected, z[take])
    g, c = pack(z[take])
    assert np.array_equal(g, gate) and np.array_equal(c, code)
    print('train pairs', len(z)//2, 'selected', counts.sum(), 'by duration', *counts)
    return z[take], events[take, 4], g, c


def ramp(x):
    u = np.clip(x, 0., 1.)
    return u*u*(3-2*u)


def rounded(x):
    return np.floor(255*x+.5).astype(int)


def pack(z):
    depth = np.maximum(-z[:, 0], 0)
    cover = rounded(ramp(depth/1.25))
    return ramp((cover/255-.04)/.9), rounded(.85*z[:, 1]*ramp(depth/1.6))


def read(g, c, mode):
    a = storm.study.SURFACE.material(c/255., g, mode)[..., 3]
    assert a.shape == (len(g), 16)
    return a


def audit(g, c):
    diff = c[::2] != c[1::2]
    groups = [int(x.sum()) for x in (g == 0, (g > 0) & (g < 1), g == 1)]
    assert groups == [143, 74, 111] and diff.sum() == 98
    first = (HERE/'patch-storm.txt').read_text().splitlines()[0]
    assert first == 'zero partial full 143 74 111 different 98'
    rows = (HERE/'patch-collision.txt').read_text().splitlines()
    for label, gate in [('actual', g), ('unit', np.ones_like(g))]:
        masks = []
        for mode in modes:
            probes = np.stack([read(gate, np.clip(c+d, 0, 217), mode) for d in (0, -1, 1)])
            equal = (rounded(probes[:, ::2]) == rounded(probes[:, 1::2])).all(axis=2)
            current = diff & equal[0]
            triple = diff & equal.all(axis=0)
            gap = 255*np.abs(probes[:, ::2]-probes[:, 1::2]).max(axis=(0, 2))
            tiny = triple & (gap < 1e-10)
            line = f'{label} {mode} current {current.sum()} triple {triple.sum()}'
            assert rows.count(line) == 1
            print(line, 'below tolerance', tiny.sum())
            masks.append((triple, tiny))
        assert np.array_equal(*masks)
        if label == 'actual':
            selected, tiny = masks[0]
            assert selected.sum() == 13 and tiny.sum() == 3
        else:
            assert not masks[0][0].any()
    return np.repeat(selected, 2)


def returns(z, events):
    rows = (HERE/'patch-return.txt').read_text().splitlines()
    assert (events[:, 2] == 184*60).all()
    for label in ('cold', 'thaw'):
        e = events.copy()
        if label == 'cold':
            e[:, 3:] = [-6, 2, -.5, .5, 4, 0, 85, 0]
        e[:, 2] = 60
        state = z.copy()
        history = []
        for minute in range(184):
            state = pond.advance(state, e, 10)
            history.append(state)
        g, c = pack(np.vstack(history))
        for mode in modes:
            b = rounded(read(g, c, mode)).reshape(184, 13, 2, 16)
            gap = np.abs(b[:, :, 0]-b[:, :, 1])
            count = gap.any(axis=(0, 2)).sum()
            line, = [r.split() for r in rows if r.startswith(f'{label} {mode} ')]
            assert (count, gap.max()) == (int(line[2]), int(line[8]))
            radius = max(min(max(k, d-k) for k in range(d+1)) for d in np.unique(gap))
            assert radius == (15 if label == 'cold' else 0)
            print(label, mode, 'ever', count, 'maximum', gap.max(), 'radius', radius)


if __name__ == '__main__':
    assert __debug__
    start, thaw, gate, code = sample()
    keep = audit(gate, code)
    returns(start[keep], thaw[keep])
