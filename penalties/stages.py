"""Trace the fixed schedule contrast through the pond material."""
import numpy as np

import influence as pairs
from ice import WAVES

S = pairs.audit.SURFACE
ARMS = ('main', 'both')
TAGS = ('continuous', 'byte')


def require(ok, context):
    if not ok:
        raise ValueError(context)


def close(actual, expected, atol=1e-12):
    np.testing.assert_allclose(actual, expected, rtol=0, atol=atol, equal_nan=False)


def network(x):
    """Evaluate the released coefficients independently of the material call."""
    uv = np.array([(i, j) for i in range(1, 8, 2) for j in range(1, 8, 2)])/8
    phase = np.random.default_rng(100).random(4)*(2*np.pi)
    angle = uv @ WAVES.T*(2*np.pi) + phase
    h = np.empty((*x.shape, 16, 9))
    h[..., :4] = np.sin(angle)
    h[..., 4:8] = np.cos(angle)
    h[..., 8] = 2*x[..., None]-1
    for layer in ('1', '2', '3'):
        h = h @ S.MODEL['w'+layer] + S.MODEL['b'+layer]
        if layer != '3':
            h = np.tanh(h)
    return np.clip(h, -1.5, 1.5)


def material(x, mask):
    g = x*mask
    require(np.all((0 <= g) & (g <= 1)), 'gate outside unit interval')
    c = network(x)
    base = .09 + .42*g
    learned = .16*g[..., None]*c[..., 2]
    rough = base[..., None] + learned
    require(np.all((.09-1e-15 <= rough) & (rough <= .75+1e-15)), 'roughness clamp')
    pre = np.ones_like(c)
    pre[..., :2] = .14*g[..., None, None]*c[..., :2]
    normal = pre/np.linalg.norm(pre, axis=-1, keepdims=True)
    reference = S.material(x, mask, 'neural')
    close(rough, reference[..., 3])
    close(normal, reference[..., :3])
    require((reference[..., 2] > 0).all(), 'normal hemisphere')
    close(pre, reference[..., :3]/reference[..., 2:3])
    return dict(input=x, gated=g, base=base, learned=learned, rough=rough,
                pre=pre, normal=normal)


def signed(field):
    # Retain a site axis and a component axis even for a single scalar.
    z = field.reshape(164, 4, 16 if field.ndim >= 3 else 1, -1)
    return (z[:, 2]-z[:, 0]) - (z[:, 3]-z[:, 1])


def pipeline(q, image):
    ice = np.maximum(0., -q[..., 0])
    rime = q[..., 1]
    t = np.minimum(ice/1.6, 1.)
    frost = .85*rime*t*t*(3.-2.*t)
    byte = np.floor(255*frost+.5)/255
    observed = image[1].reshape(164, 4, 16)
    require(np.all(byte[..., None] == observed), 'recorded byte')
    masks = image[3].reshape(164, 4, 16)
    require(np.all(masks == masks[..., :1]), 'site mask')
    mask = masks[..., 0]
    require(np.array_equal(mask[:, :2], mask[:, 2:]), 'schedule mask')
    stages = {'ice': signed(ice), 'rime': signed(rime)}
    for tag, signal in zip(TAGS, (frost, byte)):
        for name, field in material(signal, mask).items():
            stages[tag+'_'+name] = signed(field)
    return stages


def mean_product(x, y):
    return np.sum(x*y, axis=-1).mean()


def score(stages, keep, prior, arm):
    v = {name: a[keep] for name, a in stages.items()}
    rms = {k: np.sqrt(mean_product(x, x)) for k, x in v.items()}
    for (method, key), energy in prior.items():
        if method == arm:
            close(rms[key], np.sqrt(energy[keep].mean()))
    terms = {}
    for tag in TAGS:
        prefix = tag+'_'
        base, learned, full = (v[prefix+k] for k in ('base', 'learned', 'rough'))
        close(rms[prefix+'base'], .42*rms[prefix+'gated'])
        close(base + learned, full)
        terms[tag] = np.array([mean_product(base, base), mean_product(learned, learned),
                               2*mean_product(base, learned), mean_product(full, full)])
        close(terms[tag][:3].sum(), terms[tag][3], 1e-14)
    return rms, terms


def run():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    _, scores, images = pairs.predictions()
    prior = pairs.collect(scores, images)
    stages = {arm: pipeline(q, image) for (arm, q, _, _), image in zip(scores, images[1:])
              if arm in ARMS}
    print('rms subset stage main both difference direction')
    print('ms subset frost arm base learned twice_product total')
    for subset, keep in [('all', np.arange(164)), ('omit30', np.delete(np.arange(164), 30))]:
        (a, left), (b, right) = [score(stages[k], keep, prior, k) for k in ARMS]
        for name in a:
            delta = b[name]-a[name]
            print('rms', subset, name, pairs.fmt(a[name], b[name], delta), pairs.direction(delta))
        for tag in TAGS:
            diff = right[tag]-left[tag]
            close(diff[:3].sum(), diff[3], 1e-14)
            for method, row in [('main', left[tag]), ('both', right[tag]), ('difference', diff)]:
                print('ms', subset, tag, method, pairs.fmt(*row))
    print('PASS source bytes, masks, network, normal inversion, base scaling, closure and final drift')


if __name__ == '__main__':
    run()
