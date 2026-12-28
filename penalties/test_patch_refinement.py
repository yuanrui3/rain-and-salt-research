"""Check against scalar waves and recurrence-free ordered byte changes."""
from pathlib import Path
from statistics import median
import numpy as np
from test_patch_normal import scalar
from patch_normal import fixture, family, forecast, load_model
from patch_sweep import endpoints, sweep
from patch_refinement import witness


def transitions(codes, gate, base):
    rows, minutes = np.nonzero(codes[1:] != codes[:-1])
    changes = np.zeros((3, len(codes)-1), dtype=bool)
    for j in set(minutes.tolist()):
        c = codes[:, j]
        levels = np.arange(int(c[0]), int(c[-1])+1)
        v = gate[j]*base[levels]
        n = np.ones_like(v)
        n[:, :, :2] = .14*v[:, :, :2]
        n /= np.linalg.norm(n, axis=2, keepdims=True)
        r = np.floor(255*(.09+v[:, :, 2]*.16+gate[j]*levels[:, None]/255*.42)+.5)
        normal = np.floor(128+127.5*n)
        for k, data in enumerate((r, normal)):
            delta = np.diff(data, axis=0)
            # A component cannot return after changing, so counts equal runs.
            assert not ((delta.min(axis=0) < 0) & (delta.max(axis=0) > 0)).any()
            active = rows[minutes == j]
            changes[k, active] |= (data[c[active]-levels[0]] != data[c[active+1]-levels[0]]).reshape(len(active), -1).any(axis=1)
    changes[2] = changes[0] | changes[1]
    return changes


def main():
    here = Path(__file__).resolve().parent
    model = load_model()
    bases = [scalar(model, mode, 100) for mode in ('reference', 'neural')]
    starts, _, events = fixture(model)
    lines = iter((here/'patch-refinement.txt').read_text().splitlines()[1:])
    sweep_rows = np.loadtxt(here/'patch-sweep.txt', skiprows=1, dtype=int)
    values = {}
    first = {}
    for i, (z, event) in enumerate(zip(starts, events['cold'], strict=True)):
        raw, gate = forecast(z, event, family(z))
        a, b, _ = endpoints(z, event)
        _, full = sweep(a, b)
        for sample, codes in [('grid', raw), ('sweep', full)]:
            ref, net = [transitions(codes, gate, base) for base in bases]
            for k, ch in enumerate(('rough', 'normal', 'joint')):
                counts = [1+int(v[k].sum()) for v in (ref, net, ref | net)]
                assert next(lines) == ' '.join(map(str, [i, sample, ch, *counts]))
                values.setdefault((sample, ch), []).append(counts)
                if (sample, ch) == ('sweep', 'rough'):
                    assert counts[-1] == sweep_rows[i, 4]
            if sample == 'sweep':
                for tag, x, y in [('reference', ref, net), ('neural', net, ref)]:
                    idx = np.flatnonzero(y[2] & ~x[2])
                    if idx.size:
                        end = int(idx[0])+1
                        begin = int(np.flatnonzero(x[2, :end]).max(initial=-1))+1
                        first.setdefault(tag, f'tie {tag} {i} {begin} {end}')
    assert list(lines) == list(first.values())
    assert witness([0, 1, 1, 0], [3, 4, 5, 6]) == (0, 3)
    assert witness([0, 1, 0], [3, 4, 3]) is None
    doc = (here/'PatchRefinement.md').read_text()
    for (sample, ch), data in values.items():
        if sample == 'grid':
            row, = [s.split() for s in (here/'patch-normal.txt').read_text().splitlines() if s.startswith(ch+' ')]
            v = [q[2] for q in data]
            assert list(map(float, row[1:4])) == [min(v), median(v), max(v)]
        strict = [sum(q[j] < q[2] for q in data) for j in range(2)]
        width = [sum((q[j]-1).bit_length() < (q[2]-1).bit_length() for q in data) for j in range(2)]
        assert '| ' + ' | '.join(map(str, [sample, ch, *map(max, zip(*data)), *strict, *width])) + ' |' in doc


if __name__ == '__main__':
    main()
