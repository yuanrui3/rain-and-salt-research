"""Exercise the crossed loop and rejection rules on invented fields."""
import numpy as np
from cross_score import score
from crossing import classify


def test():
    points = np.random.default_rng(1947).random((4,4096,2))
    calls = set()
    def field(uv, f, phase, mode):
        j, = np.flatnonzero(np.all(points == uv, axis=(1,2)))
        key = phase, int(j), f, mode
        assert key not in calls
        calls.add(key)
        offset = {'reference': 0., 'linear': .1,
                  'procedural': .2 if j == 1 else .05}[mode]
        return uv[:,0]*.25 + (offset if f == .95 else 0.)
    archive = [f'{i} linear 0 0 0.1000000' for i in range(100,104)]
    archive += [f'{i} procedural 0 0 {0.2 if i==101 else 0.05}'
                for i in range(100,104)]
    x = score(field, archive)
    assert len(calls) == 96
    np.testing.assert_allclose(x, np.tile([-.05, .1, -.05, -.05], (4,1)))
    assert classify(x) == 'location'
    calls.clear()
    archive[0] = '100 linear 0 0 0.1000001'
    with np.testing.assert_raises(ArithmeticError):
        score(field, archive)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    test()
