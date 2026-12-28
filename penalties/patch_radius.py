"""No extra bits. Aggregate target ranges by old identity, allowing re-entry."""
from collections import Counter, defaultdict
import numpy as np
from patch_refinement import (fixture, family, forecast, load_model, endpoints, sweep,
                              columns, labels, evaluate, P, UV)


def errors(data):
    lo = data.min(axis=0)
    hi = data.max(axis=0)
    return int((hi-lo).max()), int(np.abs(data-data[0]).max())


def radii(codes, gate, old, target, model):
    r, n = columns(codes, gate, model, old)
    keys = [labels(q) for q in (r, n, np.column_stack((r, n)))]
    results = [np.zeros((len(np.unique(k)), 2), dtype=int) for k in keys]
    # At one minute only classes spanning two or more frost codes can contribute.
    for j in np.flatnonzero(codes[0] != codes[-1]):
        vals, idx = np.unique(codes[:, j], return_inverse=True)
        idx = idx.reshape(-1)
        raw = evaluate(np.tile(UV, (len(vals), 1)), np.repeat(vals/255, P), 100,
                       gate[j], model, target).reshape(-1, P, 4)
        q = np.floor(.5+(raw+[1, 1, 1, 0])*[127.5, 127.5, 127.5, 255]).astype(np.int16)
        for label, table, out in zip(keys, (q[:, :, 3:], q[:, :, :3], q), results, strict=True):
            if (table == table[0]).all():
                continue
            first = np.full(len(out), len(vals))
            last = np.zeros(len(out), dtype=int)
            np.minimum.at(first, label, idx)
            np.maximum.at(last, label, idx)
            for k in np.flatnonzero(first < last):
                out[k] = np.maximum(out[k], errors(table[idx[label == k]]))
    return results


def main():
    model = load_model()
    starts, _, events = fixture(model)
    counts = defaultdict(Counter)
    for z, e in zip(starts, events['cold'], strict=True):
        raw, gate = forecast(z, e, family(z))
        a, b, _ = endpoints(z, e)
        _, full = sweep(a, b)
        for name, codes in [('grid', raw), ('sweep', full)]:
            for old, target in [('reference', 'neural'), ('neural', 'reference')]:
                data = radii(codes, gate, old, target, model)
                for ch, pairs in zip(('rough', 'normal', 'joint'), data, strict=True):
                    counts[name, ch, old].update(map(tuple, pairs))
    print('sample channel old radius first over1_radius over1_first diameter_counts')
    for key, hist in counts.items():
        diam = Counter()
        for (d, _), n in hist.items():
            diam[d] += n
        print(*key, (max(diam)+1)//2, max(f for d, f in hist),
              sum(n for (d, f), n in hist.items() if d > 2),
              sum(n for (d, f), n in hist.items() if f > 1),
              *(f'{d}={diam[d]}' for d in sorted(diam)))


if __name__ == '__main__':
    main()
