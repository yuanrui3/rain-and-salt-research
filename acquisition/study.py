"""Cross physical histories, solver schedules and illumination timing (Plan.md)."""

import math
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from transition.cell import advance
from materials.ice import evaluate, load_model

EPS = 1e-10
EVENTS = {'A': (-6, 0, 90), 'B': (2, .5, 30), 'C': (1, .25, 40)}
OFFSETS = (-105, -35, 35, 105)
CLOCKS = ((0,)*4, OFFSETS, OFFSETS[::-1])
UV = (np.indices((4, 4)).reshape(2, -1).T + .5)/4
LIGHTS = np.array([[3, 0, 4], [-3, 0, 4], [0, 3, 4], [0, -3, 4]])/5


def same(x, y):
    np.testing.assert_allclose(x, y, rtol=0., atol=EPS, equal_nan=False)


def step(z, event, seconds, n=0):
    air, sun, rh = EVENTS[event]
    e = np.tile([1, 1, seconds, air, 0, sun, 0, 0, 0, rh, 0], (len(z), 1))
    out = advance(z, e, seconds/n if n else 0)
    if not np.all(out[:, 0] < -1.6):
        raise ValueError('lost saturated ice')
    return out


def scalar(history, parts, read=None):
    # Specialize the independent ice-only solution to this weather.
    # Radiative and air terms combine to -86, 134 and 67 W/m².
    h = -12
    r = .25
    for event in history:
        if event == 'A':
            h -= 86/85
            r = .9 + (r-.9)*math.exp(-.23)
        else:
            h += 134/85
            r *= math.exp(-.87)
        if h >= -1.6:
            raise ValueError('scalar ice thickness')
    if parts is not None:
        hours = 2/3
        r *= (1-.55*hours/parts)**parts if parts else math.exp(-.55*hours)
        if read is not None:
            r *= math.exp(-.55*read/3600)
            hours += read/3600
        h += 67*hours/85
    return h, r


def observations():
    states = []
    for history in ('AB', 'BA'):
        z = np.array([[-12., .25]])
        for i, event in enumerate(history):
            z = step(z, event, 3600)
            same(z[0], scalar(history[:i+1], None))
        states.append(z[0])
    starts = np.array(states)
    out = []
    for parts in (1, 4, 0):
        base = step(starts.copy(), 'C', 2400, parts)
        same(base, [scalar(h, parts) for h in ('AB', 'BA')])
        if not parts:
            split = starts.copy()
            for _ in range(4):
                split = step(split, 'C', 600)
            same(split, base)
        saved = base.copy()

        def read(offset):
            seconds = 120+offset
            z = step(base.copy(), 'C', seconds)
            same(z, [scalar(h, parts, seconds) for h in ('AB', 'BA')])
            return z[:, 1]

        times = (0, *OFFSETS)
        visits = np.array([read(t) for t in times])
        same(visits, np.array([read(t) for t in times[::-1]])[::-1])
        same(saved, base)
        out.append(visits)
    return np.array(out)  # schedule, time, history


def shade(material):
    n, r = material[..., :3], material[..., 3:]
    halves = LIGHTS + [0, 0, 1]
    halves /= np.linalg.norm(halves, axis=1)[:, None]
    light = np.maximum(0., n @ LIGHTS.T)
    lobe = np.maximum(0., n @ halves.T)**(2/r**2-2)
    image = light*(.3+.5*lobe)
    # For these lights the half vector has vertical component 3/sqrt(10).
    check = []
    for x, y, z, rough in material.reshape(-1, 4):
        row = []
        for side in (x, -x, y, -y):
            beam = max(0., .6*side+.8*z)
            cosine = (side+3*z)/math.sqrt(10)
            power = 2*(1-rough*rough)/(rough*rough)
            spec = math.exp(power*math.log(cosine)) if cosine > 0 else 0
            row.append(.3*beam+.5*beam*spec)
        check.append(row)
    same(image.reshape(-1, 4), check)
    return image


def measure(image, clocks):
    # schedule, measurement, history, site, light
    times = (0, *OFFSETS)
    return np.stack([np.stack([image[:, times.index(t), :, :, j]
                               for j, t in enumerate(clock)], axis=-1)
                     for clock in clocks], axis=1)


def rms(x):
    return math.sqrt(np.mean(x*x))


def score(mode, rime):
    model = load_model()
    material = np.array([evaluate(UV, .85*r, 0, 1, model, mode)
                         for r in rime.flat]).reshape(*rime.shape, len(UV), 4)
    image = shade(material)
    measured = measure(image, CLOCKS)
    sync = measure(image, (CLOCKS[0],)*3)
    same(sync, np.repeat(image[:, :1], 3, axis=1))
    duplicate = measure(np.repeat(image[:, :, :1], 2, axis=2), CLOCKS)
    same(duplicate[:, :, 0]-duplicate[:, :, 1], 0.)
    # Confirm the time assignment by chronological traversal.
    for schedule in range(3):
        for time in range(4):
            for sweep, lamp in ((1, time), (2, 3-time)):
                same(measured[schedule, sweep, :, :, lamp],
                     image[schedule, 1+time, :, :, lamp])

    def diff(x):
        return x[:, :, 0]-x[:, :, 1]

    change = diff(material)[:, 0]
    delta = change[1]-change[0]
    print(mode, 'roughness %.12f normal %.12f' %
          (rms(delta[:, 3]), rms(np.linalg.norm(delta[:, :3], axis=1))))
    d = diff(measured)
    g = d[1, 0]-d[0, 0]
    print('simultaneous drift %.12f one-error %.12f four-error %.12f' %
          (rms(g), rms(d[0, 0]-d[2, 0]), rms(d[1, 0]-d[2, 0])))
    print('continuous reverse-minus-forward %.12f' % rms(d[2, 2]-d[2, 1]))
    factor = np.zeros((3, 3, 2))
    estimates = {}
    for name, one, four in [('forward', 1, 1), ('reverse', 2, 2),
                             ('oneF-fourR', 1, 2), ('oneR-fourF', 2, 1)]:
        estimate = d[1, four]-d[0, one]
        factor.fill(0)
        factor[0, one] = (-1, 1)
        factor[1, four] = (1, -1)
        same(np.einsum('smh,smhij->ij', factor, measured), estimate)
        same(np.einsum('smh,smhij->ij', factor, sync), g)
        estimates[name] = estimate
    mean = (estimates['oneF-fourR']+estimates['oneR-fourF'])/2
    same(mean, (estimates['forward']+estimates['reverse'])/2)
    estimates['cross-mean'] = mean
    for name, estimate in estimates.items():
        ties = (abs(estimate) <= EPS) | (abs(g) <= EPS)
        wrong = np.count_nonzero((estimate*g < 0) & ~ties)
        print('%s drift %.12f error %.12f opposite %d tied-either %d' %
              (name, rms(estimate), rms(estimate-g), wrong, ties.sum()))


def main():
    rime = observations()
    effect = rime[:, 0, 0]-rime[:, 0, 1]
    print('rime one %.12f four %.12f continuous %.12f drift %.12f' %
          (*effect, effect[1]-effect[0]))
    for mode in ('reference', 'neural'):
        score(mode, rime)


if __name__ == '__main__':
    main()
