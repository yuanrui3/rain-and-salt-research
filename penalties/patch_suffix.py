"""Extra information when an existing identity must remain unchanged."""
from collections import Counter, defaultdict
import numpy as np
from patch_refinement import fixture, family, forecast, load_model, sweep, endpoints, columns, labels


def encode(old, other):
    book = defaultdict(dict)
    suffix = []
    for a, b in zip(old, other, strict=True):
        suffix.append(book[a].setdefault(b, len(book[a])))
    decoder = {a: list(row) for a, row in book.items()}
    assert [decoder[a][k] for a, k in zip(old, suffix, strict=True)] == list(other)
    return Counter(map(len, decoder.values()))


def run():
    model = load_model()
    starts, _, events = fixture(model)
    result = defaultdict(Counter)
    for z, event in zip(starts, events['cold'], strict=True):
        raw, gate = forecast(z, event, family(z))
        a, b, _ = endpoints(z, event)
        _, full = sweep(a, b)
        for sample, codes in [('grid', raw), ('sweep', full)]:
            fields = []
            for mode in ('reference', 'neural'):
                r, n = columns(codes, gate, model, mode)
                fields.append([labels(r), labels(n), labels(np.column_stack((r, n)))])
            for channel, ref, net in zip(('rough', 'normal', 'joint'), *fields, strict=True):
                result[sample, channel, 'reference'].update(encode(ref, net))
                result[sample, channel, 'neural'].update(encode(net, ref))
    print('sample channel old classes split maximum bits histogram')
    for key, hist in result.items():
        total = sum(hist.values())
        m = max(hist)
        print(*key, total, total-hist[1], m, (m-1).bit_length(),
              *(f'{k}={hist[k]}' for k in sorted(hist)))


if __name__ == '__main__':
    run()
