"""Normalize each predicted normal before forming the action interaction."""
from pathlib import Path
import numpy as np
import measure as m

HERE = Path(__file__).resolve().parent


def blend(a, b):
    assert a.shape == b.shape and a.shape[-1] == 3
    for vec in (a, b):
        np.testing.assert_allclose(np.linalg.norm(vec, axis=-1), 1., atol=1e-12, rtol=0)
    mid = (a+b)/2
    length = np.linalg.norm(mid, axis=-1, keepdims=True)
    if np.any(length == 0):
        raise ValueError('antipodal pair')
    return mid, mid/length, float(length.min())


def angular(a, b):
    cross = np.cross(a, b)
    sine = np.linalg.norm(cross, axis=-1, keepdims=True)
    cosine = (a*b).sum(axis=-1, keepdims=True)
    if np.any((sine == 0) & (cosine < 0)):
        raise ValueError('antipodal pair')
    axis = cross/np.where(sine == 0, 1, sine)
    half = np.arctan2(sine, cosine)/2
    return np.cos(half)*a + np.sin(half)*np.cross(axis, a)


def scores(x, y):
    err = x-y
    action = err[:, :, 1]-err[:, :, 0]
    contrast = action[:, 0]-action[:, 1]
    return np.array([(v*v).sum(axis=-1).mean() for v in (err, action, contrast)])


def alternate(x, y):
    def terms(v):
        wet, cold = v[:, 0], v[:, 1]
        orders = wet-cold
        return v, np.diff(v, axis=2), orders[:, 1]-orders[:, 0]
    return np.array([np.mean(np.linalg.norm(a-b, axis=-1)**2)
                     for a, b in zip(terms(x), terms(y), strict=True)])


def run():
    states = m.base.inputs()
    table = m.trial.fit(*m.trial.training())
    rows = [r.split() for r in (HERE/'material-choice.txt').read_text().splitlines()[1:]]
    print('step forecast fit min_length method endpoint action interaction')
    for step in (2, 10):
        truth = m.study.material(states[step], 'reference')[..., :3]
        predictions = m.forecast(step, states[step])
        for arm in ('WeatherFlag', 'Combined'):
            p = predictions[arm]
            a = m.study.material(p, 'reference')[..., :3]
            base = scores(a, truth)
            np.testing.assert_allclose(base, alternate(a, truth), atol=1e-12, rtol=0)
            for fit, material in [('table', m.trial.table_surface(p, m.study.IDS, table)),
                                  ('neural', m.study.material(p, 'neural'))]:
                b = material[..., :3]
                assert truth.shape == a.shape == b.shape == (512, 2, 2, 64, 3)
                mid, unit, minimum = blend(a, b)
                other = angular(a, b)
                np.testing.assert_allclose(unit, other, atol=1e-12, rtol=0)
                np.testing.assert_allclose(np.linalg.norm(unit, axis=-1), 1., atol=1e-12, rtol=0)
                row, = [r for r in rows if r[:4] == [str(step), arm, 'normal', fit]]
                for name, x in [('mid', mid), ('unit', unit), ('fit', b)]:
                    delta = scores(x, truth)-base
                    check = alternate(other if name == 'unit' else x, truth)-alternate(a, truth)
                    np.testing.assert_allclose(delta, check, atol=1e-12, rtol=0)
                    if name != 'unit':
                        old = float(row[8]) if name == 'mid' else 2*float(row[4])
                        assert abs(delta[2]-old*1e-6) <= 1e-12
                    print(step, arm, fit, f'{minimum:.9f}', name, *(f'{d*1e6:.9f}' for d in delta))


if __name__ == '__main__':
    run()
