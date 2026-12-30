"""Point identity controls for the forecast scorer. All responses are invented."""
from unittest.mock import patch
import numpy as np
import study

pairs = study.base.trial.pairs
N = 512
assert __debug__ and np.array_equal(study.IDS, np.arange(N))


def indexed_positions():
    # Reconstruct the stratified points in row-major order, before scoring.
    rng = np.random.Generator(np.random.PCG64(8261))
    return np.array([[(np.array(divmod(j, 8)) + rng.random(2))/8
                      for j in range(64)] for _ in range(4)])


EXPECTED = indexed_positions()


def check_points(coords, phase):
    if coords.shape != (64, 2) or not np.array_equal(coords, EXPECTED[phase]):
        raise ValueError('point identity or order')


def reject_bad_labels():
    pts = EXPECTED[2]
    duplicate = pts.copy()
    duplicate[17] = pts[23]
    swapped = pts.copy()
    swapped[[17, 23]] = pts[[23, 17]]
    for bad in (pts[:-1], duplicate, swapped):
        try:
            check_points(bad, 2)
        except ValueError:
            continue
        raise AssertionError('bad point list accepted')


def example(case, r, p):
    # A single night carries nonzero location tags, different for each action.
    y = np.zeros((N, 2, 2))
    y[30] = [[.25, .75], [.25, .75]]
    prediction = y.copy()
    if case != 'opposite':
        y[30, 1] = 0.
    if case == 'flat':
        y.fill(0.)
    captured = {}
    calls = set()

    def injected(uv, tags, seed, scale, weights, mode):
        phase = seed - 100
        assert phase in range(4) and scale == 1 and weights is None
        assert mode in ('reference', 'neural') and (mode, phase) not in calls
        calls.add((mode, phase))
        blocks = uv.reshape(-1, 64, 2)
        check_points(blocks[0], phase)
        assert np.all(blocks == EXPECTED[phase])
        actual = (y if mode == 'reference' else prediction)[phase::4]
        np.testing.assert_array_equal(tags, np.repeat(actual.ravel(), 64))
        out = np.zeros((len(tags), 4))
        out[:, 2] = 1.
        if phase == 2:
            ref = mode == 'reference'
            position = EXPECTED[2, r if ref else p]
            at = np.all(uv == position, axis=1)
            if case == 'opposite':
                parked, idle = (0., 0., 1., .2), (.6, 0., .8, .6)
                if not ref:
                    parked, idle = idle, parked
                out[at & (tags == .25)] = parked
                out[at & (tags == .75)] = idle
            else:
                out[at & (tags == .75)] = (-.6, 0., .8, .75) if ref else (.6, 0., .8, .25)
        return out

    original = study.material

    def retain(z, mode):
        captured[mode] = original(z, mode)
        return captured[mode]

    with patch.object(pairs, 'evaluate', injected), patch.object(study, 'material', retain):
        ref = study.material(y, 'reference')
        row, detail = study.assess(y, ref, prediction, np.zeros(N, dtype=bool))
    assert len(calls) == 8
    # Check each signed input response at its assigned point before pooling.
    for mode, material in captured.items():
        is_ref = mode == 'reference'
        truth = np.zeros_like(material[:, :, 0])
        if case == 'opposite':
            truth[30, :, r if is_ref else p] = np.array([.6, 0., -.2, .4]) * (1 if is_ref else -1)
        elif not is_ref:
            truth[30, :, p] = [.6, 0., -.2, .25]
        elif case == 'angled':
            truth[30, 0, r] = [-.6, 0., -.2, .75]
        np.testing.assert_allclose(material[:, :, 1]-material[:, :, 0], truth, atol=1e-15, rtol=0)

    length = np.sqrt(.4)
    if case == 'angled':
        rough = [.5 if r == p else 1., .25]
        normal = [1.2 if r == p else 2*length, length]
    elif case == 'flat':
        rough, normal = [.25]*2, [length]*2
    else:
        rough, normal = [.8]*2, [2*length]*2
    target = np.array(rough + normal)
    np.testing.assert_allclose(detail[1:]*N*64, target, rtol=0, atol=1e-14)
    np.testing.assert_allclose(row[-2:]*N*128, [sum(rough), sum(normal)], rtol=0, atol=1e-14)
    return np.r_[row, detail]


if __name__ == '__main__':
    reject_bad_labels()
    for case in ('angled', 'flat', 'opposite'):
        aligned = example(case, 17, 17)
        np.testing.assert_array_equal(aligned, example(case, 23, 23))
        split = example(case, 17, 23)
        if case == 'angled':
            assert np.all(split[4:6] > aligned[4:6])
        else:
            np.testing.assert_allclose(aligned, split, rtol=0, atol=1e-15)
    print('PASS location identities and shared or one-sided relocation')
