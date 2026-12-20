"""Recover a signed action effect with drying hidden between observations."""
from collections import Counter
from itertools import combinations
from math import sqrt

import numpy as np

from class_risk import partition, squared_distances, measure
from compare import f, matched, close
import reference as ref

LOSSES = range(97)
CHANNELS = ('film', 'roughness', 'normal')


def scalar_loss(k):
    """Event arithmetic in 1/256 mm units, independent of the array replay."""
    def level(x, y, stamp):
        before = 64 if y >= 0 else 0
        if stamp and 4*x*x + 9*y*y <= 144:
            before += 128
        if x <= 0:
            before //= 2
        return max(0, before - k)
    return [[level(x, y, branch) for x, y in ref.POINTS] for branch in (False, True)]


def inputs():
    np.testing.assert_array_equal(f.XY, ref.POINTS)
    first, initial = matched(8)
    last, original = matched(12)
    before = (first * 256).astype(int)
    np.testing.assert_array_equal(before/256, first)
    films = np.maximum(0, before[None] - np.arange(97)[:, None, None])
    assert films.shape == (97, 2, 221)
    scalar = np.array([scalar_loss(k) for k in LOSSES])
    np.testing.assert_array_equal(scalar, films)
    np.testing.assert_array_equal(films[0], before)
    np.testing.assert_array_equal(films[64]/256, last)
    np.testing.assert_array_equal(films[96]/256, np.maximum(0., first-.375))
    assert np.all(films[:, 1] >= films[:, 0])
    return films, initial, original


def targets(units):
    values = units / 256
    material = np.empty((*values.shape, 4))
    for k, branches in enumerate(values):
        for j, field in enumerate(branches):
            material[k, j] = f.evaluate(f.UV, field, 100, field > 0, mode='reference')
            oracle = [ref.surface(x, y, h) for (x, y), h in zip(ref.POINTS, field, strict=True)]
            close(material[k, j], oracle)
    action = material[:, 1] - material[:, 0]
    film = values[:, 1] - values[:, 0]
    return (film[..., None], action[..., 3:], action[..., :3]), material


def labels(films):
    masks = films > 0
    point = int(films[0, 1].argmax())
    deepest = max(scalar_loss(0)[1])
    assert 0 < deepest < 256
    assert ref.POINTS[point] == min(xy for xy, h in zip(ref.POINTS, scalar_loss(0)[1],
                                                       strict=True) if h == deepest)
    print('sensor_xy_cm', *ref.POINTS[point], 'initial_units', deepest)
    both = [np.packbits(m).tobytes() for m in masks]
    one = [np.packbits(m[1]).tobytes() for m in masks]
    result = {'none': [0]*97, 'stamp': one, 'both': both}
    for step in (16, 4, 1):
        result[f'depth{step}'] = [(b, int(h)//step)
                                   for b, h in zip(both, films[:, 1, point], strict=True)]
    result['loss'] = list(LOSSES)
    for i, j in combinations(LOSSES, 2):
        stamp = np.array_equal(masks[i, 1], masks[j, 1])
        pair = stamp and np.array_equal(masks[i, 0], masks[j, 0])
        expected = [True, stamp, pair]
        for step in (16, 4, 1):
            a, b = (max(0, deepest-k)//step for k in (i, j))
            expected.append(pair and a == b)
        expected.append(False)
        assert [v[i] == v[j] for v in result.values()] == expected
        assert expected == sorted(expected, reverse=True)
    return result


def run():
    films, first, last = inputs()
    data, material = targets(films)
    close(material[0], first)
    close(material[64], last)
    keys = labels(films)
    matrices = [squared_distances(v) for v in data]
    previous = None
    risks = {}
    for name, obs in keys.items():
        classes = partition(obs)
        sizes = Counter(map(len, classes))
        counts = ','.join(f'{k}x{v}' for k, v in sorted(sizes.items()))
        scores = [measure(v, obs, d) for v, d in zip(data, matrices, strict=True)]
        if previous is not None:
            for new, old in zip(scores, previous, strict=True):
                assert new[0] <= old[0] and new[1] <= old[1] and new[3] >= old[3]
        previous = scores
        risks[name] = [sqrt(row[0]) for row in scores]
        print('classes', name, len(classes), counts, 'unique_film', f'{scores[0][3]}/97')
        for channel, (risk, bound, pair, _) in zip(CHANNELS, scores, strict=True):
            assert (risk == 0) == (bound == 0) == (pair is None)
            witness = 'none' if pair is None else f'{pair[0]},{pair[1]}'
            print('score', name, channel, f'{sqrt(risk):.12e}', f'{sqrt(bound):.12e}', witness)
    assert not any(risks['loss'])
    stored = np.broadcast_to(films[0], films.shape)
    masked = np.where(films > 0, stored, 0)
    for policy, fields, info in [('carry', stored, 'none'), ('clear', masked, 'both')]:
        predictions, _ = targets(fields)
        errors = [sqrt(np.sum((a-b)**2)/(97*221))
                  for a, b in zip(data, predictions, strict=True)]
        assert all(x + 1e-12 >= y for x, y in zip(errors, risks[info], strict=True))
        print('policy', policy, *(f'{x:.12e}' for x in errors))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
