"""Reconstruct conservative projection bounds from printed summaries only."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path

from projection import EPS, percentage, summary


KEYS = list(product(('2','10'), ('WeatherFlag','Combined'), ('table','neural')))


def interval(pair):
    scale = 10**8
    a, b = pair
    lo, hi = (a*scale)//1, -((-b*scale)//1)
    assert 0 <= lo <= hi
    return f'[{lo//scale}.{lo%scale:08d}, {hi//scale}.{hi%scale:08d}]'


def rows(text):
    items = {}
    for line in text.splitlines():
        p = line.split()
        if len(p) < 4 or p[0] != 'cell' or p[3] != 'normal':
            continue
        if len(p) != 18:
            raise ValueError('unexpected normal row')
        key = p[1],p[2],p[4]
        if key not in KEYS or key in items:
            raise ValueError('unexpected, repeated or unpaired summary')
        s,r,t,s2,r2,t2,cross,change = map(F,p[5:13])
        if abs(t2-s2-r2-cross) > 4*EPS or abs(t2-s2-change) > 3*EPS:
            raise ValueError('inconsistent mean squares')
        counts = list(map(int,p[15:]))
        if min(counts) < 0 or sum(counts) != 512:
            raise ValueError('night count changed')
        m,f,first,second,verdict = summary(s,r,t,s2,r2)
        if verdict == 'rises' and not t > s or verdict == 'falls' and not t < s:
            raise ValueError('contrast and fraction disagree')
        items[key] = interval(m), interval(f), percentage(first), percentage(second), verdict
    if set(items) != set(KEYS):
        raise ValueError('incomplete summary')
    return items


def report(text):
    data = rows(text)
    lines = ['# What the published normal errors imply about opposing projections', '',
             'We projected the forecast error and the additional material error onto the same uniformly chosen direction in a mathematical calculation. The event of interest is that one projection is strictly positive while the other is strictly negative. We can bound how frequently this must occur using the [published averages](results.txt) alone.', '',
             'The sampling unit is a uniformly chosen synthetic night, one of its 64 registered points and a direction. Each row uses the same 512 training nights. Replay steps and materials are repeated analyses. WeatherFlag has weather and order. Combined also receives a four-bit frost reading at arrival.', '',
             '## Lower bounds on probability', '',
             'The final two columns are separate lower bounds on the same probability, rounded down to 0.01 percentage point. The true probability may be larger than either bound. These numbers cannot rank the actual frequencies.', '',
             '| Replay | Predictor | Material | Mean projected overlap | Fraction of projected material error | Elementary bound | Angular bound |',
             '|---|---|---|---|---|---:|---:|']
    for key in KEYS:
        step, model, material = key
        m,f,one,two,_ = data[key]
        lines.append(f'| {step} s | {model} | {material} | {m} | {f} | {one} | {two} |')
    labels = [r[-1] for r in data.values()]
    lines.extend(['', '## Why the fraction differs from a frequency', '',
                  'On opposing projections the overlap is the smaller magnitude. Elsewhere it is zero. The fraction divides mean overlap by mean absolute projected material error. Above half, adding the material error reduces mean vector length. Below half it increases that length. This gives the following classifications after allowing for printing precision.', '',
                  f'* Mean length increases in {labels.count("rises")} comparisons.',
                  f'* Mean length decreases in {labels.count("falls")} comparisons.',
                  f'* The threshold remains unresolved in {labels.count("unresolved")} comparisons.', '',
                  'The intervals enclose rounding of the archived inputs only. The [calculation](ProjectionPlan.md) uses the angle between two residual vectors. It makes no assumption about the illumination of a rendered surface. Opposing signs alone do not establish an improvement because the second projection can overshoot the first.', '',
                  'Run `python -B cancellation/projection_report.py` to reproduce these tables. The [input audit](figure.py) independently checks the archived signs, squared errors and night counts.'])
    return '\n'.join(lines)+'\n'


if __name__ == '__main__':
    print(report(Path(__file__).with_name('results.txt').read_text()), end='')
