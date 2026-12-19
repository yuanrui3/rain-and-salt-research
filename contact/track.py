"""Exploratory check of published track-depth summaries. See Track.md.

Depths adapted from Poteko, Volk and Noack (2023), Table 3,
https://doi.org/10.15150/lt.2023.3285, copyright the authors.
CC BY 4.0 https://creativecommons.org/licenses/by/4.0/
Selected depth columns, transposed and converted from cm to integer mm.
"""
from fractions import Fraction as F
from itertools import combinations


PRESSURE = ("0.5", "0.7", "1.8", "2.0")
MANUAL = (43, 49, 74, 72)
DEPTH = {
    "US_0.5m": (9, 17, 18, 28),
    "US_1m": (13, 19, 21, 26),
    "US_3m": (15, 19, 23, 24),
    "UAV_range": (122, 104, 128, 117),
    "UAV_95-5": (67, 66, 74, 74),
    "UAV_90-10": (55, 54, 59, 59),
}


def mean_absolute(values):
    return F(sum(map(abs, values)), len(values))


def calibration(errors):
    bottom, top = min(errors), max(errors)
    offset, worst = F(top + bottom, 2), F(top - bottom, 2)
    # Independent half-mm grid. A subtraction outside this range cannot help.
    trial = [(max(abs(e - F(k, 2)) for e in errors), F(k, 2))
             for k in range(2 * bottom, 2 * top + 1)]
    assert min(trial) == (worst, offset)
    # Rounding allows +/-1 mm for each s-r. Enlarge all intervals equally.
    def possible(radius):
        left = max(e - 1 - radius for e in errors)
        right = min(e + 1 + radius for e in errors)
        return left <= right
    optimistic = next(F(k, 2) for k in range(top - bottom + 1) if possible(F(k, 2)))
    assert optimistic == max(0, worst - 1)
    return offset, worst, optimistic


def evaluate(label, depths):
    assert len(depths) == len(MANUAL) == len(PRESSURE) == 4
    residual = [s - r for s, r in zip(depths, MANUAL)]
    offset, worst, optimistic = calibration(residual)
    differences = []
    same = opposite = tied = strict = 0
    for i, j in combinations(range(4), 2):
        r = MANUAL[j] - MANUAL[i]
        s = depths[j] - depths[i]
        gap = s - r
        assert gap == residual[j] - residual[i]
        assert gap == (depths[j] - offset) - (depths[i] - offset) - r
        differences.append(gap)
        same += r*s > 0
        opposite += r*s < 0
        tied += r*s == 0
        survives = (r > 1 and s < -1) or (s > 1 and r < -1)
        assert survives == all(a*b < 0 for a in (r-1, r+1) for b in (s-1, s+1))
        strict += survives
        print("pair", label, PRESSURE[i], PRESSURE[j], r, s, gap, int(survives))
    assert same + opposite + tied == 6 and strict <= opposite
    maximum = max(map(abs, differences))
    assert maximum == 2 * worst
    print("summary", label, mean_absolute(residual), mean_absolute(differences),
          maximum, same, opposite, tied, strict, offset, worst, optimistic)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    print("depths in mm, pressures in bar")
    print("pair method low high manual_response other_response gap strict_opposite")
    print("summary method endpoint_MAE response_MAE max_gap same opposite tied strict_opposite"
          " subtract worst_after_offset optimistic")
    for name, values in DEPTH.items():
        evaluate(name, values)
    print("PASS signs, residuals, offset grid, rounding intervals and invariance")
