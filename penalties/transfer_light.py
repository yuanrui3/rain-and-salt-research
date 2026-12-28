"""Worst packed light ambiguity across target sequences sharing an old identity."""
from collections import defaultdict
import numpy as np
from patch_light import signal
from patch_refinement import (fixture, family, forecast, load_model, evaluate, UV, P,
                              endpoints, sweep, columns, labels)

MODES = ('reference', 'neural')


def packed(codes, gate, mode, model):
    raw = evaluate(np.tile(UV, (codes.size, 1)), np.repeat(codes.ravel()/255, P), 100,
                   np.repeat(np.tile(gate, len(codes)), P), model, mode)
    q = np.floor(.5+(raw+[1, 1, 1, 0])*[127.5, 127.5, 127.5, 255]).astype(int)
    assert q.min() >= 0 and q.max() <= 255
    return q.reshape(*codes.shape, P, 4)


def light(q):
    n = q[..., :3]/127.5-1
    return signal(n/np.linalg.norm(n, axis=-1, keepdims=True), q[..., 3]/255)


def groups():
    model = load_model()
    starts, _, events = fixture(model)
    for i, (z, e) in enumerate(zip(starts, events['cold'], strict=True)):
        a, b, _ = endpoints(z, e)
        _, codes = sweep(a, b)
        _, gate = forecast(z, e, family(z))
        ids = [labels(np.column_stack(tuple(columns(codes, gate, model, m)))) for m in MODES]
        for k, mode in enumerate(MODES):
            classes = defaultdict(dict)
            for j, (old, new) in enumerate(zip(ids[k], ids[1-k], strict=True)):
                classes[old].setdefault(new, j)
            yield mode, len(classes), None
            for choices in classes.values():
                if len(choices) == 1:
                    continue
                x, y = choices.values()
                pair = codes[[x, y]]
                src = packed(pair, gate, mode, model)
                assert np.array_equal(src[0], src[1])
                q = packed(pair, gate, MODES[1-k], model)
                assert np.abs(q[0]-q[1]).max() == 1
                yield mode, 0, ((i, x, y), q)


def main(data):
    for mode in MODES:
        total = split = positive = 0
        best = None
        for old, n, example in data:
            if old != mode:
                continue
            total += n
            if example is None:
                continue
            split += 1
            key, q = example
            responses = light(q)
            gap = np.abs(responses[0]-responses[1])
            positive += int(gap.max() > 1e-10)
            t, site, lamp = np.unravel_index(gap.argmax(), gap.shape)
            row = (-gap.max(), *key, t+1, site, lamp)
            if best is None or row < best:
                best = row
                values = responses[:, t, site, lamp]
                pair = q[:, t, site]
        print(mode, total, split, positive)
        if best is not None:
            print('peak', *best[1:], *(f'{v:.10f}' for v in (-best[0], -best[0]/2)))
            for color, value in zip(pair, values, strict=True):
                print('target', *color, f'{value:.10f}')


if __name__ == '__main__':
    main(list(groups()))
