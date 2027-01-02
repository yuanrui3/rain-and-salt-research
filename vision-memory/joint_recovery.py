"""O1am. Exact two-observation alarm laws for the synthetic recovery example."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from dropout import METHODS, NOISE, TICKS, predict


def cells(p, gap=None, redraw=False):
    """Integrate over available ticks. The control redraws ticks 11 and 12 at 7 s."""
    if type(p) is not F or p not in NOISE or type(redraw) is not bool:
        raise ValueError('expected an exact planned noise level and boolean control')
    if gap is not None and (type(gap) is not int or gap not in TICKS):
        raise ValueError('invalid deletion tick')
    shared = [t for t in range(9, 15) if t != gap]
    extra = [t for t in (11, 12) if redraw and t != gap]
    ticks = shared + extra
    den, num = p.denominator, p.numerator
    total = den ** len(ticks)
    counts = [[0]*4 for _ in METHODS]
    for flips in product((0, 1), repeat=len(ticks)):
        n = sum(flips)
        weight = num**n * (den-num)**(len(ticks)-n)
        # An extra observation overwrites only the later window's copy.
        first, second = {}, {}
        for i, (tick, error) in enumerate(zip(ticks, flips)):
            value = int(tick < 12) ^ error
            if i < len(shared) and tick <= 12:
                first[tick] = value
            if tick >= 11:
                second[tick] = value
        early = predict(first, 12, gap, p)
        late = predict(second, 14, gap, p)
        for row, a, b in zip(counts, early, late):
            if a is not None and b is not None:
                row[2*int(2*a >= 1) + int(2*b >= 1)] += weight
    if any(sum(row) not in (0, total) for row in counts):
        raise ArithmeticError('partial support')
    return {m: tuple(F(x, total) for x in row) if sum(row) else None
            for m, row in zip(METHODS, counts)}


def describe(row, control):
    if row is None:
        return None
    neither, late, early, both = row
    a, b = early+both, late+both
    return dict(cells=row, redraw=control, marginals=(a,b), mean=(a+b)/2,
                both=both, either=1-neither, covariance=both-a*b,
                conditional=both/a if a else None)


def compare(left, right):
    if left is None or right is None:
        return None
    delta = {k: left[k]-right[k] for k in ('mean','both','either')}
    return dict(delta=delta, ties=[k for k,v in delta.items() if not v],
                reversed=[k for k in ('both','either') if delta[k]*delta['mean'] < 0],
                equal_marginals=left['marginals']==right['marginals'],
                equal_cells=left['cells']==right['cells'])


def result(p, gap=None):
    raw, control = cells(p, gap), cells(p, gap, True)
    laws = {m: describe(raw[m], control[m]) for m in METHODS}
    contrasts = {a+'-'+b: compare(laws[a], laws[b]) for a,b in (
        ('history','current'), ('history','persistence'), ('fallback','current'))}
    return dict(noise=p, gap_tick=gap, laws=laws, contrasts=contrasts)


if __name__ == '__main__':
    for p in NOISE:
        for gap in (None, *TICKS):
            print(json.dumps(result(p, gap), default=str, sort_keys=True))
