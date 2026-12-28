"""Group by scalar old runs and scan every changed target code within each run."""
from pathlib import Path
from collections import defaultdict
import numpy as np
from test_patch_refinement import scalar, transitions
from patch_radius import fixture, load_model, endpoints, sweep, family, forecast


def target_table(g, base):
    f = np.arange(218)/255
    q = np.empty((218, 16, 4))
    n = np.ones((218, 16, 3))
    n[:, :, :2] = .14*g*base[:, :, :2]
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    q[:, :, :3] = 127.5*(1+n)
    q[:, :, 3] = 255*(.09+g*(.42*f[:, None]+.16*base[:, :, 2]))
    return np.floor(q+.5).astype(int)


def audit(codes, gate, base, changes, channel):
    edges = np.r_[0, np.flatnonzero(changes)+1, len(codes)]
    result = np.zeros((len(edges)-1, 2), dtype=int)
    for j in np.flatnonzero(codes[0] != codes[-1]):
        table = target_table(gate[j], base)[:, :, channel]
        c = codes[:, j]
        for k in np.flatnonzero(c[edges[:-1]] != c[edges[1:]-1]):
            data = table[c[edges[k]:edges[k+1]]]
            span = np.ptp(data, axis=0).max()
            err = np.abs(data-data[0]).max()
            result[k] = np.maximum(result[k], [span, err])
    return result


def main():
    model = load_model()
    starts, _, events = fixture(model)
    modes = ('reference', 'neural')
    phases = (100, 0, 142, 251)
    bases = {(m, p): scalar(model, m, p) for p in phases for m in modes}
    results = defaultdict(list)
    for z, e in zip(starts, events['cold'], strict=True):
        a, b, _ = endpoints(z, e)
        _, codes = sweep(a, b)
        _, gate = forecast(z, e, family(z))
        for i, m in enumerate(modes):
            runs = transitions(codes, gate, bases[m, 100])
            for phase in phases:
                target = bases[modes[1-i], phase]
                for changes, ch, sl in zip(runs, ('rough','normal','joint'),
                                           (slice(3,4), slice(0,3), slice(None)), strict=True):
                    out = audit(codes, gate, target, changes, sl)
                    results[str(phase), m, ch].append(out)
    root = Path(__file__).resolve().parent
    known = {(r[2], r[1]): r for r in map(str.split, (root/'patch-radius.txt').read_text().splitlines())
             if r[0] == 'sweep'}
    for line in (root/'patch-radius-phase.txt').read_text().splitlines()[1:]:
        row = line.split()
        parts = results.pop(tuple(row[:3]))
        d, f = np.concatenate(parts).T
        fails = sum(int(p[:, 0].max() > 2 or p[:, 1].max() > 1) for p in parts)
        assert list(map(int, row[3:])) == [len(d), max(d), (max(d)+1)//2, max(f),
                                           (d > 2).sum(), (f > 1).sum(), fails]
        if row[0] == '100':
            old = known.pop(tuple(row[1:3]))
            assert row[5:9] == old[3:7]
            assert old[7:] == [f'{i}={n}' for i, n in enumerate(np.bincount(d))]
    assert not results and not known


if __name__ == '__main__':
    main()
