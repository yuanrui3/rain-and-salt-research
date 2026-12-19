"""Continuous and byte timing diagnostic (Speed.md)."""

from math import log

import numpy as np
import study
import verify

SCALES = (1., .5, .25, .125)
ORDERS = ('one', 'four')


def samples(scale):
    seconds = [120, *(120+scale*t for t in study.OFFSETS)]
    starts = np.array([[-12., .25], [-12., .25]])
    for i, history in enumerate(('AB', 'BA')):
        for event in history:
            starts[i] = study.step(starts[i:i+1], event, 3600)[0]
    readings = []
    for i, parts in enumerate((1, 4)):
        base = study.step(starts.copy(), 'C', 2400, parts)
        series = []
        for t in seconds:
            f = .85*study.step(base.copy(), 'C', t)[:, 1]
            ref = [verify.frost(ab, ORDERS[i], t) for ab in (True, False)]
            study.same(f, ref)
            study.same(np.rint(255*f), [round(255*x) for x in ref])
            series.append(f)
        readings.append(series)
    return np.array(readings)


def crossings():
    for schedule in ORDERS:
        for ab in (True, False):
            centre = 255*verify.frost(ab, schedule, 120)
            byte = round(centre)
            result = []
            for edge in (byte+.5, byte-.5):
                t = 3600/.55*log(centre/edge)
                if abs(t) <= 105:
                    study.same(255*verify.frost(ab, schedule, 120+t), edge)
                    result.append('%.6f' % t)
                else:
                    result.append('none')
            print(schedule, 'AB' if ab else 'BA', 'target', byte, 'earlier later', *result)


def contrasts(values, mode):
    model = study.load_model()
    mat = []
    for f in values.flat:
        surface = study.evaluate(study.UV, f, 0, 1, model, mode)
        study.same(surface, [verify.material(pt, f, mode) for pt in study.UV])
        mat.append(surface)
    image = study.shade(np.array(mat).reshape(*values.shape, 16, 4))
    d = study.measure(image, study.CLOCKS)
    effect = d[:, :, 0]-d[:, :, 1]
    sync, forward, reverse = effect[1]-effect[0]
    return forward-sync, (forward+reverse)/2-sync


def polynomial():
    for degree in range(4):
        for t in study.OFFSETS:
            def mean(x):
                return ((-x)**degree+x**degree)/2
            study.same((4*mean(t/2)-mean(t))/3, float(degree == 0))


def main():
    polynomial()
    crossings()
    series = [samples(s) for s in SCALES]
    for scale, values in zip(SCALES, series):
        codes = np.rint(values*255)
        print('offset scale', scale, 'byte changes',
              np.count_nonzero(codes[:, 1:] != codes[:, :1]), 'of 16')
    print('material representation offset-scale forward mean extrapolated comparison')
    for mode in ('reference', 'neural'):
        for packing in ('continuous', 'byte'):
            def run(f):
                if packing == 'byte':
                    f = np.rint(f*255)/255
                return contrasts(f, mode)
            study.same(run(samples(0)), 0)
            previous = None
            for scale, values in zip(SCALES, series):
                forward, mean = run(values)
                extra = 'na na'
                if previous is not None:
                    error = study.rms((4*mean-previous)/3)
                    gap = error-study.rms(mean)
                    outcome = 'tie' if abs(gap) <= study.EPS else (
                        'improves' if gap < 0 else 'worsens')
                    extra = '%.12g %s' % (error, outcome)
                print(mode, packing, scale, '%.12g %.12g' %
                      (study.rms(forward), study.rms(mean)), extra)
                previous = mean


if __name__ == '__main__':
    main()
