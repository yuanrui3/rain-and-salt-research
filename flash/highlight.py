"""Window-level highlight scores on already registered scalar observations."""
from dataclasses import dataclass
from fractions import Fraction
from math import fsum, inf, nextafter

import numpy as np

from interpolation import sample, valid_keys

METHODS = ('mean', 'nearest', 'linear')


@dataclass(frozen=True)
class Frame:
    ids: tuple
    values: object
    total: int
    excluded: dict
    clipped: int


def percentile(values):
    """Exact 95th percentile of a vector of finite binary64 values."""
    k, remainder = divmod(19 * (len(values) - 1), 20)
    j = k + int(remainder != 0)
    work = np.partition(values, (k, j))
    low, high = Fraction(float(work[k])), Fraction(float(work[j]))
    return low + (high - low) * remainder / 20


def bright(values, threshold):
    # A rounded cut may equal the first sample strictly above the exact cut.
    cut = float(threshold)
    if Fraction(cut) > threshold:
        cut = nextafter(cut, -inf)
    return values > cut


def overlap(a, b):
    union = int(np.count_nonzero(a | b))
    return int(np.count_nonzero(a & b)) / union if union else None


def summarize(rows):
    shared = tuple(i for i, row in enumerate(rows) if None not in row)
    result = {}
    for j, method in enumerate(METHODS):
        valid = [row[j] for row in rows if row[j] is not None]
        result[method] = dict(
            scored=len(valid), empty=len(rows) - len(valid),
            disagreement=1 - fsum(valid)/len(valid) if valid else None,
            common_disagreement=(1 - fsum(rows[i][j] for i in shared)/len(shared)
                                 if shared else None))
    return result, shared


def unpack(window, frames):
    if not valid_keys(frames, window.fit + window.test):
        raise ValueError('unexpected, buffered or missing rank')
    ids = frames[window.left].ids
    if (type(ids) is not tuple or not ids or any(type(i) is not int or i < 0 for i in ids)
            or len(set(ids)) != len(ids)):
        raise ValueError('require unique integer pixel IDs')
    pixels, coverage = {}, {}
    for rank in window.fit + window.test:
        frame = frames[rank]
        if (type(frame.ids) is not tuple or any(type(i) is not int for i in frame.ids)
                or frame.ids != ids):
            raise ValueError(f'pixel identity mismatch at rank {rank}')
        if (type(frame.total) is not int or frame.total != frames[window.left].total
                or type(frame.clipped) is not int or not 0 <= frame.clipped <= frame.total
                or not isinstance(frame.excluded, dict)
                or any(not isinstance(k, str) or not k.strip() or type(v) is not int or v < 0
                       for k, v in frame.excluded.items())
                or sum(frame.excluded.values()) + len(ids) != frame.total):
            raise ValueError(f'inconsistent coverage at rank {rank}')
        if np.ma.isMaskedArray(frame.values):
            raise ValueError(f'masked intensities at rank {rank}')
        pixels[rank] = sample(frame.values, len(ids))
        coverage[rank] = dict(total=frame.total, retained=len(ids),
                              fraction=len(ids)/frame.total, excluded=dict(frame.excluded),
                              clipped=frame.clipped)
    return ids, pixels, coverage


def region(window, times, prepared):
    _, pixels, coverage = prepared
    fit = {r: pixels[r] for r in window.fit}
    held = {r: pixels[r] for r in window.test}
    threshold = percentile(np.concatenate(list(fit.values())))
    primary = window.score(fit, held, times)
    rows, errors = [], []
    for rank, *images in window.predict(fit, times):
        truth = held[rank]
        mask = bright(truth, threshold)
        level = percentile(truth)
        rows.append([overlap(mask, bright(x, threshold)) for x in images])
        errors.append([float(abs(percentile(x) - level)) for x in images])
    scores, shared = summarize(rows)
    for j, method in enumerate(METHODS):
        scores[method]['percentile_mae'] = fsum(row[j] for row in errors)/len(errors)
        scores[method]['intensity_mae'] = getattr(primary, method)
    return dict(coverage=coverage, threshold=str(threshold), methods=scores,
                common_frames=tuple(window.test[i] for i in shared), common_count=len(shared),
                difference=primary.difference)


def compare(window, times, subject, control, *, basis, encoding):
    """Keep the two regions together. Eligibility must be established separately."""
    if basis not in ('elapsed', 'rank') or encoding not in ('linear', 'encoded'):
        raise ValueError('label the time basis and intensity encoding')
    clock = tuple(times)
    window.schedule(clock)
    if basis == 'rank' and clock != tuple(range(window.count)):
        raise ValueError('rank clock must use consecutive zero-based indices')
    a, b = unpack(window, subject), unpack(window, control)
    if not set(a[0]).isdisjoint(b[0]):
        raise ValueError('shared pixels between subject and stationary control')
    return dict(basis=basis, encoding=encoding, subject=region(window, clock, a),
                control=region(window, clock, b))
