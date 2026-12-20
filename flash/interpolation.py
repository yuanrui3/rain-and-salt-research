"""Primary interpolation diagnostic for prepared, registered scalar samples only."""
from dataclasses import dataclass
from math import fsum
from operator import index

import numpy as np


@dataclass(frozen=True)
class Scores:
    mean: float
    nearest: float
    linear: float

    @property
    def difference(self):
        return self.linear - min(self.mean, self.nearest)


def sample(row, size):
    raw = np.asarray(row)
    if raw.ndim != 1 or not raw.size or raw.dtype.kind not in 'iuf':
        raise ValueError('expected a nonempty vector of real intensities')
    if size is not None and raw.size != size:
        raise ValueError('common pixel support required')
    values = raw.astype(np.float64, copy=False)
    if not np.isfinite(values).all():
        raise ValueError('invalid intensity on the common support')
    return values


def valid_keys(data, ranks):
    return (all(type(k) is int for k in data) and set(data) == set(ranks))


@dataclass(frozen=True)
class Window:
    count: int
    start: int
    stop: int
    buffer: int

    def __post_init__(self):
        fields = self.count, self.start, self.stop, self.buffer
        if any(type(x) is not int for x in fields) or self.buffer < 0:
            raise ValueError('invalid split')
        if not 0 <= self.left < self.start < self.stop <= self.right < self.count:
            raise ValueError('require a nonempty window with two flanking frames')

    @property
    def left(self):
        return self.start - self.buffer - 1

    @property
    def right(self):
        return self.stop + self.buffer

    @property
    def fit(self):
        return (*range(self.left + 1), *range(self.right, self.count))

    @property
    def test(self):
        return tuple(range(self.start, self.stop))

    def schedule(self, times):
        """Ordered integer ticks in capture order. Never infer time from filenames."""
        values = tuple(times)
        if len(values) != self.count or any(isinstance(x, (bool, np.bool_)) for x in values):
            raise ValueError('wrong count or boolean timestamp')
        clock = tuple(index(x) for x in values)
        if any(b <= a for a, b in zip(clock, clock[1:])):
            raise ValueError('times must be strictly increasing')
        left, right = clock[self.left], clock[self.right]
        # Integer differences avoid losing fine clock ticks to an absolute epoch.
        return tuple((self.left if t - left <= right - t else self.right, (t - left) / (right - left))
                     for t in clock[self.start:self.stop])

    def predict(self, fit, times):
        """Use only the fitting ranks. The test intensities and buffers are absent."""
        if not valid_keys(fit, self.fit):
            raise ValueError('wrong fitting ranks')
        plan = self.schedule(times)
        left = sample(fit[self.left], None)
        right = sample(fit[self.right], left.size)
        # Center first so a constant non-binary fraction remains an exact tie.
        offset = np.zeros_like(left)
        for i in self.fit:
            offset += sample(fit[i], left.size) - left
        mean = left + offset / len(self.fit)
        for r, (which, weight) in zip(self.test, plan, strict=True):
            nearest = left if which == self.left else right
            yield r, mean, nearest, left + weight * (right - left)

    def score(self, fit, held, times):
        """Use a fixed common pixel vector for all ranks and methods."""
        if not valid_keys(held, self.test):
            raise ValueError('wrong evaluation ranks')
        errors = []
        with np.errstate(over='raise', invalid='raise'):
            for rank, *images in self.predict(fit, times):
                observed = sample(held[rank], images[0].size)
                errors.append([float(np.mean(np.abs(image - observed))) for image in images])
        return Scores(*(fsum(column) / len(self.test) for column in zip(*errors, strict=True)))
