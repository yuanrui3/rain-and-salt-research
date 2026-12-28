"""Independent endpoint differences using monotone scalar waves."""
from pathlib import Path
import numpy as np
from test_patch_refinement import transitions, scalar
from patch_refinement import fixture, family, forecast, load_model, endpoints, sweep
from patch_radius import errors


def spans(codes, gate, base, change, ch):
    cuts = np.r_[0, np.flatnonzero(change)+1, len(codes)]
    first, last = codes[cuts[:-1]], codes[cuts[1:]-1]
    result = np.zeros(len(first), dtype=int)
    for j in np.flatnonzero((first != last).any(axis=0)):
        rows = np.flatnonzero(first[:, j] != last[:, j])
        f = np.array([first[rows, j], last[rows, j]])
        v = base[f]*gate[j]
        n = np.ones_like(v)
        n[..., :2] = v[..., :2]*.14
        n /= np.linalg.norm(n, axis=-1, keepdims=True)
        rough = .09+gate[j]*(f[..., None]/255)*.42+v[..., 2]*.16
        obs = np.concatenate((127.5*(n+1), 255*rough[..., None]), axis=-1)
        a, b = np.floor(obs+.5).astype(int)
        channels = {'rough': slice(3, 4), 'normal': slice(0, 3), 'joint': slice(0, 4)}
        d = np.abs(a-b)[:, :, channels[ch]].max(axis=(1, 2))
        result[rows] = np.maximum(result[rows], d)
    return result


def main():
    assert errors(np.array([[0], [2], [4]])) == (4, 4)
    assert errors(np.array([[2], [0], [4]])) == (4, 2)
    assert errors(np.array([[3], [3]])) == (0, 0)
    root = Path(__file__).resolve().parent
    suffix = {tuple(s[:3]): tuple(map(int, s[3:5])) for s in
              map(str.split, (root/'patch-suffix.txt').read_text().splitlines()[1:])}
    model = load_model()
    starts, _, events = fixture(model)
    modes = ('reference', 'neural')
    bases = [scalar(model, mode, 100) for mode in modes]
    results = {key: [] for key in suffix}
    for z, e in zip(starts, events['cold'], strict=True):
        raw, gate = forecast(z, e, family(z))
        a, b, _ = endpoints(z, e)
        _, full = sweep(a, b)
        for sample, codes in [('grid', raw), ('sweep', full)]:
            # This independently verifies coordinate monotonicity for both materials.
            runs = [transitions(codes, gate, base) for base in bases]
            for m, mode in enumerate(modes):
                for j, ch in enumerate(('rough', 'normal', 'joint')):
                    d = spans(codes, gate, bases[1-m], runs[m][j], ch)
                    results[sample, ch, mode].append(d)
    for line in (root/'patch-radius.txt').read_text().splitlines()[1:]:
        row = line.split()
        key = tuple(row[:3])
        d = np.concatenate(results.pop(key))
        assert (len(d), np.count_nonzero(d)) == suffix[key]
        assert d.max() == 1
        assert row[3:7] == ['1', '1', '0', '0']
        assert row[7:] == [f'{i}={count}' for i, count in enumerate(np.bincount(d))]
    assert not results


if __name__ == '__main__':
    main()
