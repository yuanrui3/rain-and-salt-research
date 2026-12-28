"""Exact rational threshold order for a frozen two-endpoint interpolation."""
from fractions import Fraction
from math import floor
import numpy as np
from test_patch_return import fixture, load_model, scalar, path, smooth, MODES
from test_patch_witness import bracket
from patch_fill import count


def sweep(left, right):
    events = {}
    initial = []
    half = Fraction(1, 2)
    for i, (a, b) in enumerate(zip(left, right, strict=True)):
        a, b = Fraction(float(a)), Fraction(float(b))
        assert 0 <= a <= b <= 217
        initial.append(floor(a+half))
        for level in range(initial[-1]+1, floor(b+half)+1):
            x = (level-half-a)/(b-a)
            assert 0 < x <= 1
            events.setdefault(x, []).append(i)
    locations = sorted(events)
    changes = np.zeros((1+len(locations), len(initial)), dtype=np.uint8)
    changes[0] = initial
    for k, x in enumerate(locations, 1):
        changes[k, events[x]] = 1
    return locations, np.cumsum(changes, axis=0, dtype=np.uint8)


def endpoints(z, event):
    _, lo, hi, _ = bracket(z)
    signals = []
    heats = []
    for r in (lo, hi):
        trajectory = list(path((z[0], r), event, False))
        signals.append([216.75*smooth(-h/1.6)*u for h, u in trajectory])
        heats.append([h for h, u in trajectory])
    assert heats[0] == heats[1]
    return signals[0], signals[1], heats[0]


def readout(codes, heats, base):
    result = np.empty((len(codes), len(heats), 32), dtype=np.uint8)
    for j, h in enumerate(heats):
        cover = floor(.5+255*smooth(-h/1.25))
        gate = smooth((cover/255-.04)/.9)
        table = np.floor(.5+255*(.09+gate*base)).astype(int)
        assert (np.diff(table, axis=0) >= 0).all()
        assert table.min() >= 0 and table.max() <= 255
        result[:, j] = table[codes[:, j]]
    return result.reshape(len(codes), -1)


def run():
    model = load_model()
    base = np.concatenate([scalar(model, mode, 100) for mode in MODES], axis=1)
    starts, _, events = fixture(model)
    print('id changes simultaneous right_tie exact lookup restart')
    for i, (z, event) in enumerate(zip(starts, events['cold'], strict=True)):
        left, right, heat = endpoints(z, event)
        x, codes = sweep(left, right)
        multi = int(((codes[1:]-codes[:-1]).sum(axis=1) > 1).sum())
        print(i, len(x), multi, int(1 in x), *count(readout(codes, heat, base)))


if __name__ == '__main__':
    run()
