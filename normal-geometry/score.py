"""Reconstruct both registered normal fields and score the frozen comparisons."""
from pathlib import Path
import sys
from unittest.mock import patch
import numpy as np
from geometry import close, decisions, distances, reduce_sites

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'spill'))
from ranking_inputs import recover, stages, alt


def observations():
    actual = alt.fields
    captured = []

    def observe(state, ref):
        result = actual(state, ref)
        captured.append(result)
        return result

    with patch.object(alt, 'fields', observe):
        inputs = recover()
    for (arm, (primary, secondary)), data in zip(inputs.items(), captured, strict=True):
        for name, i in [('byte', 1), ('continuous', 0)]:
            assert np.array_equal(secondary[i], data[name+'_input'])
            first = stages.material(primary[i], primary[2])['normal']
            second = data[name+'_normal']
            assert first.shape == second.shape == (164, 4, 16, 3)
            close(first, second)
            yield arm, name, first, second


def reference():
    rows = {}
    for line in (ROOT/'penalties/stages.txt').read_text().splitlines():
        f = line.split()
        if f[:1] == ['rms'] and f[2] in ('byte_normal', 'continuous_normal'):
            key = (f[1], f[2].split('_')[0])
            assert key not in rows
            rows[key] = [float(f[3]), float(f[4])]
    assert len(rows) == 4
    return rows


def run():
    expected = reference()
    scores = {}
    for arm, name, first, second in observations():
        paths = distances(first, False), distances(second, True)
        close(paths[0][..., :3], paths[1][..., :3], 1e-11)
        for subset in ('all', 'omit30'):
            rms = [reduce_sites(d, subset == 'omit30') for d in paths]
            close(*rms)
            scores[subset, name, arm] = rms

    print('path subset frost arm E C A L U')
    for name in ('byte', 'continuous'):
        for subset in ('all', 'omit30'):
            checks = []
            for i, path in enumerate(('direct', 'rotation')):
                m, b = [scores[subset, name, arm][i] for arm in ('main', 'both')]
                close([m[0], b[0]], expected[subset, name])
                checks.append(decisions(m, b))
                for arm, row in [('main', m), ('both', b), ('difference', (b-m)[:3])]:
                    suffix = checks[-1] if arm == 'difference' else ()
                    print(path, subset, name, arm, *(format(v, '.11e') for v in row), *suffix)
            assert checks[0] == checks[1]
    print('PASS paired paths, pointwise bounds, published E, RMS and ordering')


if __name__ == '__main__':
    run()
