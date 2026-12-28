"""Can exact labels be reused across fixed synthetic materials?"""
import numpy as np
from patch_normal import fixture, family, forecast, load_model, evaluate, UV, P
from patch_sweep import endpoints, sweep


def columns(codes, gate, model, mode):
    row, minute = np.nonzero(codes[1:] != codes[:-1])
    keys = sorted(set(zip(minute.tolist(), codes[row+1, minute].tolist())) |
                  set(enumerate(codes[0].tolist())))
    t, f = np.array(keys).T
    out = evaluate(np.tile(UV, (len(keys), 1)), np.repeat(f/255, P), 100,
                   np.repeat(gate[t], P), model, mode).reshape(len(keys), P, 4)
    q = np.floor(.5+(out+np.array([1, 1, 1, 0]))*[127.5, 127.5, 127.5, 255]).astype(int)
    assert q.min() >= 0 and q.max() <= 255
    lut = np.zeros((184, 218), dtype=np.uint8)
    for field in (q[:, :, 3:], q[:, :, :3]):
        for j in np.unique(minute):
            selected = t == j
            _, label = np.unique(field[selected].reshape(selected.sum(), -1), axis=0, return_inverse=True)
            lut[j, f[selected]] = label.reshape(-1)
        yield lut[np.arange(184), codes]


def labels(matrix):
    raw = np.ascontiguousarray(matrix)
    flat = raw.view(np.dtype((np.void, raw.dtype.itemsize*raw.shape[1]))).ravel()
    return np.unique(flat, return_inverse=True)[1].reshape(-1)


def witness(a, b):
    first = {}
    best = None
    for j, label in enumerate(a):
        i = first.setdefault(label, j)
        if b[i] != b[j] and (best is None or (i, j) < best):
            best = (i, j)
    return best


def main():
    model = load_model()
    starts, _, events = fixture(model)
    examples = {}
    print('family sample channel reference neural paired')
    for i, (z, event) in enumerate(zip(starts, events['cold'], strict=True)):
        raw, gate = forecast(z, event, family(z))
        mask = np.r_[True, (raw[1:] != raw[:-1]).any(axis=1)]
        a, b, _ = endpoints(z, event)
        _, full = sweep(a, b)
        for name, codes in [('grid', raw[mask]), ('sweep', full)]:
            modes = []
            for m in ('reference', 'neural'):
                r, n = columns(codes, gate, model, m)
                modes.append([labels(r), labels(n), labels(np.column_stack((r, n)))])
            for field, ref, net in zip(('rough', 'normal', 'joint'), *modes, strict=True):
                pair = labels(np.column_stack((ref, net)))
                print(i, name, field, *[len(np.unique(x)) for x in (ref, net, pair)])
                if (name, field) == ('sweep', 'joint'):
                    for tag, x, y in [('reference', ref, net), ('neural', net, ref)]:
                        w = witness(x, y)
                        if w is not None:
                            examples.setdefault(tag, (i, *w))
    for tag, w in examples.items():
        print('tie', tag, *w)


if __name__ == '__main__':
    main()
