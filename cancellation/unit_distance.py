"""Secondary mean-distance check using the same registered normals."""
import numpy as np
from unit_blend import HERE, m, angular, blend


def average(x, y):
    e = x-y
    a = e[:, :, 1]-e[:, :, 0]
    return np.array([np.linalg.norm(v, axis=-1).mean() for v in (e, a, a[:, 0]-a[:, 1])])


def separate(x, y):
    def split(v):
        response = v[:, :, 1]-v[:, :, 0]
        diff = v[:, 0]-v[:, 1]
        return v, response, diff[:, 1]-diff[:, 0]
    values = []
    for u, v in zip(split(x), split(y), strict=True):
        i, j, k = np.moveaxis(u-v, -1, 0)
        values.append(np.hypot(i, np.hypot(j, k)).mean())
    return np.array(values)


def run():
    states = m.base.inputs()
    table = m.trial.fit(*m.trial.training())
    rows = [r.split() for r in (HERE/'results.txt').read_text().splitlines()]
    print('step forecast fit method endpoint action interaction')
    for step in (2, 10):
        truth = m.study.material(states[step], 'reference')[..., :3]
        predictions = m.forecast(step, states[step])
        for arm in ('WeatherFlag', 'Combined'):
            p = predictions[arm]
            a = m.study.material(p, 'reference')[..., :3]
            base = average(a, truth)
            other = separate(a, truth)
            np.testing.assert_allclose(base, other, atol=1e-12, rtol=0)
            for fit, material in [('table', m.trial.table_surface(p, m.study.IDS, table)),
                                  ('neural', m.study.material(p, 'neural'))]:
                b = material[..., :3]
                mid, unit, _ = blend(a, b)
                row, = [r for r in rows if r[:5] == ['cell', str(step), arm, 'normal', fit]]
                for name, x in [('mid', mid), ('unit', unit), ('fit', b)]:
                    delta = average(x, truth)-base
                    independent = separate(angular(a, b) if name == 'unit' else x, truth)-other
                    np.testing.assert_allclose(delta, independent, atol=1e-12, rtol=0)
                    if name == 'fit':
                        assert abs(base[2]-float(row[5])) <= 1e-12
                        assert abs(delta[2]-(float(row[7])-float(row[5]))) <= 1e-12
                    print(step, arm, fit, name, *(f'{d*1e6:.9f}' for d in delta))


if __name__ == '__main__':
    run()
