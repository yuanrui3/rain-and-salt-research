"""Windowed intensity prediction on synthetic arrays. No image input."""
import numpy as np
import audit

FIT = np.r_[0:35, 65:100]
TEST = np.arange(40, 60)
METHODS = ('mean', 'nearest', 'linear')


def fixture(case):
    rank = np.arange(100)
    time = rank * (rank + 1)
    q = time[:, None] / 16384
    i = np.arange(64)
    base = np.where(i < 4, 0.5, 0.25)
    slope = (1 + i % 8) / 32
    patch = np.tile(base, (100, 1))
    panel = np.full((100, 16), 0.125)
    if case in ('surface', 'rank'):
        patch += q * slope
    elif case == 'local':
        patch *= 1 + q * slope / base
    elif case == 'global':
        patch *= 1 + q
        panel *= 1 + q
    elif case == 'transient':
        patch[45:55, :4] += 0.125
    elif case != 'static':
        raise ValueError(case)
    return np.hstack((patch, panel)), rank if case == 'rank' else time


def nearest(fit_times, query):
    return np.abs(query[:, None] - fit_times).argmin(axis=1)


def predict(frames, time):
    if frames.shape != (100, 80) or time.shape != (100,) or not np.all(np.diff(time) > 0):
        raise ValueError('Expected 100 ordered times and two fixed patches')
    fit = frames[FIT]
    left, right = fit[34], fit[35]
    alpha = (time[TEST] - time[34]) / (time[65] - time[34])
    return np.stack((np.broadcast_to(fit.mean(0), (20, 80)),
                     fit[nearest(time[FIT], time[TEST])],
                     left + alpha[:, None] * (right - left))), np.quantile(fit[:, :64], .95)


def measure(frames, time):
    predictions, threshold = predict(frames, time)
    target = frames[TEST]
    residual = abs(predictions - target)
    mae = residual[:, :, :64].mean(2).mean(1)
    panel = residual[:, :, 64:].mean(2).mean(1)
    drift = abs(target[:, 64:] - frames[0, 64:]).mean()
    patch = predictions[:, :, :64]
    truth = target[:, :64]
    quantile = abs(np.quantile(patch, .95, axis=2) - np.quantile(truth, .95, axis=1)).mean(1)
    seen, wanted = patch > threshold, truth > threshold
    intersection = (seen & wanted).sum(2)
    union = (seen | wanted).sum(2)
    iou = np.divide(intersection, union, where=union > 0, out=np.zeros_like(union, float))
    empty = (union == 0).sum(1)
    average = np.divide(iou.sum(1), 20-empty, where=empty < 20, out=np.full(3, np.nan))
    return predictions, threshold, np.stack((mae, quantile, average, empty, panel), axis=1), drift


def main():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    assert nearest(np.array([1, 3]), np.array([2])).item() == 0
    assert len(FIT) == 70 and not np.isin(TEST, FIT).any()
    rows = {}
    for case in ('static', 'surface', 'local', 'global', 'transient', 'rank'):
        frames, time = fixture(case)
        p, threshold, metrics, drift = measure(frames, time)
        coverage = np.isfinite(frames).sum()
        clipped = np.count_nonzero((frames <= 0) | (frames >= 1))
        assert coverage == frames.size and clipped == 0
        changed = frames.copy()
        changed[35:65] = np.nan
        control, level = predict(changed, time)
        np.testing.assert_array_equal(p, control)
        assert level == threshold
        audit.verify(case, frames, p, threshold, metrics, drift)
        delta = metrics[2, 0] - min(metrics[:2, 0])
        rows[case] = frames, p, metrics, delta, drift
        print(f'{case}  valid {coverage}/{frames.size}  clipped {clipped}  threshold {threshold:.9f}')
        print('method     patch MAE    p95 error          IoU  empty    panel MAE')
        for label, (mae, tail, iou, empty, panel) in zip(METHODS, metrics, strict=True):
            ratio = 'NA' if np.isnan(iou) else f'{iou:.9f}'
            print(f'{label:8} {mae:.9f}  {tail:.9f}  {ratio:>11}  {int(empty):5}  {panel:.9f}')
        print(f'Linear minus best control {delta:+.9f}  panel drift {drift:.9f}')
    for x, y in zip(rows['surface'], rows['local'], strict=True):
        np.testing.assert_array_equal(x, y)
    np.testing.assert_array_equal(rows['static'][1], rows['transient'][1])
    assert (rows['static'][2][:, 0] == 0).all()
    assert rows['surface'][2][2, 0] < 1e-12 and rows['surface'][3] < 0
    assert rows['rank'][2][2, 0] > 1e-12
    assert rows['global'][4] > 0 and rows['global'][2][2, 4] < 1e-12
    assert rows['transient'][2][2, 0] > 0 and rows['transient'][3] == 0
    print('PASS scalar references, bright sets, tie rule, excluded data and paired controls')


if __name__ == '__main__':
    main()
