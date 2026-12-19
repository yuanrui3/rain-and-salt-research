"""Inspect the deterministic training run at solver and material boundaries."""
from contextlib import redirect_stdout
from copy import deepcopy
from io import StringIO
from pathlib import Path
from unittest.mock import patch

import numpy as np

import study
from reproduce import compare_lines

POND = study.obs.pond
SURFACE = study.SURFACE
CONTROLS = (('coarse', 3600), ('step60', 60), ('limit', 0))
METHODS = [name for name, _ in CONTROLS] + [
    'endpoint', 'history', 'schedule', 'both', 'main', 'scaled']


def record():
    """Observe existing functions without substituting their numerical results."""
    calls, designs, scores, images = [], [], [], []
    advance, fit, score, evaluate = POND.advance, study.crossfit, study.score, SURFACE.evaluate

    def step(state, events, seconds):
        args = state.copy(), events.copy(), seconds
        result = advance(state, events, seconds)
        calls.append((*args, result.copy()))
        return result

    def train(x, folds, ref):
        designs.append(x.copy())
        return fit(x, folds, ref)

    def observe(name, q, ref, fine, *args):
        scores.append((name, q.copy(), ref.copy(), fine.copy()))
        return score(name, q, ref, fine, *args)

    def shade(uv, frost, instance, mask, model, mode):
        images.append((uv.copy(), frost.copy(), instance, mask.copy(), mode))
        return evaluate(uv, frost, instance, mask, model, mode)

    report = StringIO()
    with patch.object(POND, 'advance', step), patch.object(study, 'score', observe), \
            patch.object(study, 'crossfit', train), patch.object(SURFACE, 'evaluate', shade), \
            redirect_stdout(report):
        study.main()
    saved = Path(__file__).with_name('weather.txt').read_text(encoding='utf8')
    compare_lines(report.getvalue(), saved, 'penalties/weather.txt')
    return calls, designs, scores, images


def required(condition, label):
    if not condition:
        raise ValueError(label)


def same(a, b, label):
    required(np.array_equal(a, b) and np.isfinite(a).all(), label)


def fixture():
    initial, events = POND.generate('train')
    rows = [i for i, hist in enumerate(events) if hist[3, 2] in (1440, 1920, 2400, 2880, 3360)]
    z, e = initial[rows], events[rows]
    required(len(rows) == 328 and all(i % 2 == 0 and j == i + 1
                                      for i, j in zip(rows[::2], rows[1::2])), 'training selection')
    same(z[::2], z[1::2], 'initial states')
    same(e[::2], e[1::2, [0, 2, 1, 3, 4], :], 'history reversal')
    required((e[::2, 1, 8] > 0).all() and (e[::2, 2, 8] == 0).all(), 'wet first')
    return z, e


def codes(state):
    # Independent smoothstep polynomial and nearest-byte reconstruction.
    def ramp(x):
        t = np.minimum(1., np.maximum(0., x))
        return 3*t**2 - 2*t**3
    heat, rime = state.reshape(-1, 2).T
    depth = np.maximum(-heat, 0.)
    cover = np.floor(.5 + 255*ramp(depth/1.25))
    frost = np.floor(.5 + 255*.85*rime*ramp(depth/1.6))
    return ramp((cover/255. - .04)/.90), frost


def check_shading(entry, mode, state, gate):
    uv, frost, instance, weight, actual_mode = entry
    required(instance == 100 and mode == actual_mode, 'material identity')
    sites = np.array([(u, v) for u in (.125, .375, .625, .875)
                      for v in (.125, .375, .625, .875)])
    same(uv, np.tile(sites, (len(gate), 1)), 'surface coordinates')
    expected = np.repeat(gate, 16)
    required(weight.shape == expected.shape and
             np.all(np.abs(weight - expected) <= 1e-12), 'cover gate')
    same(frost, np.repeat(codes(state)[1], 16)/255., 'frost code')


def check(trace, source):
    calls, designs, scores, images = trace
    required(len(calls) == 21 and len(designs) == 1, 'physical call count')
    required([s[0] for s in scores] == METHODS and len(images) == 10, 'method list')
    z, weather = source
    records = iter(calls)

    def consume(start, forcing, step, label):
        actual, events, seconds, out = next(records)
        required(seconds == step, 'solver step')
        same(start, actual, label)
        same(events[:, 2], forcing[:, 2], 'duration')
        same(events, forcing, 'weather')
        required(out.shape == start.shape and np.isfinite(out).all(), 'physical result')
        return out

    for block in range(3):
        z = consume(z, weather[:, block], 10, 'prefix')
    common = weather[:, 3]
    ref = consume(z, common, 10, 'reference start').reshape(164, 2, 2)
    fine = consume(z, common, 2, 'reference start').reshape(164, 2, 2)
    for index, (_, step) in enumerate(CONTROLS):
        for schedule in range(2):
            first, second = common.copy(), common.copy()
            first[:, 2] = 480 if schedule == 0 else common[:, 2] - 480
            second[:, 2] -= first[:, 2]
            middle = consume(z, first, step, 'restart')
            end = consume(middle, second, step, 'handoff')
            for branch in (0, 1):
                cell = 2*schedule + branch
                rows = slice(branch, None, 2)
                if index == 0:
                    features = np.hstack((middle[rows], second[rows], end[rows]))
                    same(designs[0][:, cell], features, 'features')
                same(scores[index][1][:, cell], end[rows], 'control')
        if step != 3600:
            for _ in range(2):
                consume(z, common, step, 'control start')
    required(next(records, None) is None, 'extra calls')
    gate, _ = codes(ref)
    check_shading(images[0], 'reference', ref, gate)
    for (_, prediction, reference, finer), image in zip(scores, images[1:]):
        same(reference, ref, 'reference')
        same(finer, fine, 'finer')
        required(prediction.shape == (164, 4, 2), 'prediction shape')
        repeated = np.repeat(gate.reshape(164, 1, 2), 2, axis=1).ravel()
        check_shading(image, 'neural', prediction, repeated)


def reject_faults(trace, source):
    for label in ('weather', 'duration', 'restart', 'handoff', 'features', 'control',
                  'cover gate', 'frost code', 'surface coordinates', 'reference start'):
        bad = deepcopy(trace)
        calls, design, scores, images = bad
        if label == 'weather':
            calls[6][1][1, 3] += .5
        elif label == 'duration':
            calls[5:9] = calls[7:9] + calls[5:7]
        elif label == 'restart':
            calls[7][0][2, 0] += .2
        elif label == 'handoff':
            calls[6][0][0, 0] -= .1
        elif label == 'features':
            design[0][:, [0, 2]] = design[0][:, [2, 0]]
        elif label == 'control':
            scores[0][1][:, [0, 1]] = scores[0][1][:, [1, 0]]
        elif label == 'cover gate':
            images[0][3][0] += .01
        elif label == 'frost code':
            images[-1][1][-1] += 1/255.
        elif label == 'surface coordinates':
            images[1][0][[0, 1]] = images[1][0][[1, 0]]
        elif label == 'reference start':
            calls[4][0][0, 1] += .02
        try:
            check(bad, source)
        except ValueError as error:
            if str(error) != label:
                raise
            print('reject', label)
        else:
            raise AssertionError(label)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    source = fixture()
    trace = record()
    check(trace, source)
    calls, designs, scores, images = trace
    print('PASS released report and physical calls', len(calls))
    print('pairs', len(source[0])//2, 'branches', len(source[0]),
          'schedule cells', designs[0].shape[0]*designs[0].shape[1])
    print('method cells', sum(q.shape[0]*q.shape[1] for _, q, _, _ in scores),
          'material samples including reference', sum(len(x[0]) for x in images))
    print('closed samples including reference', sum(int(np.sum(x[3] == 0)) for x in images))
    reject_faults(trace, source)
    check(trace, source)
    print('PASS original trace rechecked')
