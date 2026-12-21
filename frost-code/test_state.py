"""Two invented ice states. No neural evaluation or fitted histories."""
from pathlib import Path
import sys
from math import exp, floor
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/'shelter'), str(ROOT/'transition')]
from check import packed
from cell import advance


def scalar(x, rime):
    def curve(t):
        return 1 if t >= 1 else t*t*(3-2*t)
    return [floor(255*y+.5) for y in (curve(x/1.25), x/10, .85*rime*curve(x/1.6))]


def run():
    # Both thicknesses round to 41 in the 10 mm depth channel.
    x = [1.61, 1.62]
    initial = np.array([[-v, .8] for v in x])
    event = np.tile([.5, .5, 1800, 0., 0., .5, 0., 0., 0., 50., 0.], (2, 1))
    before = packed(initial)
    np.testing.assert_array_equal(before, [scalar(v, .8) for v in x])
    np.testing.assert_array_equal(before[0], before[1])
    # Radiation adds 112/85 mm equivalent per hour on both frozen branches.
    after = advance(initial, event, 0)
    expected = [[-v+56/85, .8*exp(-.315)] for v in x]
    np.testing.assert_allclose(after, expected, atol=1e-14, rtol=0.)
    later = packed(after)
    np.testing.assert_array_equal(later, [scalar(-h, r) for h, r in expected])
    np.testing.assert_array_equal(before[0], [255, 41, 173])
    np.testing.assert_array_equal(later, [[218, 24, 81], [220, 25, 82]])
    print('before', before.tolist(), 'after', later.tolist())


if __name__ == '__main__':
    run()
