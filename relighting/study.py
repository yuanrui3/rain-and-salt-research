"""Two distinct material ambiguities under known light on a fixed site."""
import numpy as np

VIEW = np.array([0., 0., 1.])
S = np.sqrt(8.)/3
LIGHTS = {'X+': (S, 0, 1/3), 'X-': (-S, 0, 1/3), 'E': (.6, 0, .8),
          'Y': (0, S, 1/3), 'EY': (0, .6, .8)}
PAIRS = {'tilt': (((0, 7/25, 24/25), 2), ((0, -7/25, 24/25), 2)),
         'width': ((VIEW, 2), (VIEW, 4)), 'null': ((VIEW, 2), (VIEW, 2))}
TOL = 1e-12


def render(n, p, light):
    h = VIEW + light
    h /= np.linalg.norm(h)
    for v in (light, n, h, VIEW):
        assert abs(np.linalg.norm(v)-1) <= TOL and v[2] > 0
    nl, nh = np.dot(n, light), np.dot(n, h)
    assert nl > 0 and nh > 0
    value = (p+2)*nl*nh**p/8
    assert 0 < value < 1
    return value


def gap(values):
    return values[0]-values[1]


def errors(prediction, reference):
    return np.mean(abs(prediction-reference)), abs(gap(prediction)-gap(reference))


def records():
    for name, pair in PAIRS.items():
        for key, light in LIGHTS.items():
            obs = np.array([render(n, p, light) for n, p in pair])
            swap, pooled = obs[::-1], np.full(2, obs.mean())
            yield name, key, np.array([*obs, gap(obs), *errors(swap, obs), *errors(pooled, obs)])


def main():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    print('pair light A B A_minus_B swap_MAE swap_contrast_error mean_MAE mean_contrast_error')
    for name, key, row in records():
        print(name, key, *(f'{v:.12f}' for v in row))


if __name__ == '__main__':
    main()
