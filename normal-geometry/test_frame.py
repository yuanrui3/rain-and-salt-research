"""Check which state reaches the registered pond material. No fitted storms."""
from pathlib import Path
import sys
from unittest.mock import patch
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'shelter'))
import check as surface


def run():
    f = np.arange(256)/255.
    outputs = []
    original = surface.evaluate

    def observe(uv, frost, instance, mask, model, mode):
        assert instance == 100 and model is surface.MODEL
        assert np.array_equal(uv, np.tile(surface.UV, (256, 1)))
        assert frost.shape == mask.shape == (4096,)
        return original(uv, frost, instance, mask, model, mode)

    for mode in ('neural', 'reference'):
        with patch.object(surface, 'evaluate', observe):
            for coverage in (0., .5, 1.):
                g = np.full_like(f, coverage)
                before = surface.material(f, g, mode).copy()
                # Perturb frost, coverage and request order between identical calls.
                surface.material(1-f, 1-g, mode)
                reverse = surface.material(f[::-1], g, mode)[::-1]
                after = surface.material(f, g, mode)
                assert np.array_equal(before, after)
                np.testing.assert_allclose(before, reverse, atol=1e-12, rtol=0)
                assert before.shape == (256, 16, 4)
                outputs.append(before)
        clear, partial, full = outputs[-3:]
        assert np.all(clear == [0., 0., 1., .09])
        for a, b in ((partial, full), (full[:1], full)):
            assert np.max(abs(a[..., :3]-b[..., :3])) > 1e-6
            assert np.max(abs(a[..., 3]-b[..., 3])) > 1e-6
    print('PASS repeated and reordered calls, two modes, three masks, 256 inputs and 16 sites')


if __name__ == '__main__':
    run()
