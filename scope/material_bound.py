"""Test the frozen grid of roughness tables. No weather data or refits."""
from fractions import Fraction as F
from itertools import combinations, product
from math import inf, sqrt
from pathlib import Path
from statistics import median
import sys
import numpy as np
from integer_bound import bounds
from scalar_bound import factor
from test_quantized import local

ROOT = Path(__file__).resolve().parents[1]
ANCHORS = tuple(map(F, ('0.15','0.45','0.70','0.95')))
PAIRS = tuple(combinations(ANCHORS,2))


def decode(mode):
    sys.path[:0] = [str(ROOT/'materials'),str(ROOT/'coverage')]
    from ice import evaluate
    from independent import shader
    uv = np.array(list(product((1,3,5,7),repeat=2)))/8
    f = np.arange(256)/255
    values = evaluate(np.tile(uv,(256,1)),np.repeat(f,16),100,1,
                      mode='reference' if mode=='analytic' else mode)[:,3].reshape(256,16)
    if mode == 'base':
        check = np.tile((.09 + .42*f)[:,None],(1,16))
    else:
        # The independent renderer expects a fixed batch of 164 x 4 inputs.
        batch = np.zeros((164,4))
        batch.flat[:256] = f
        check = shader(batch,np.ones_like(batch),mode)[...,3].reshape(-1,16)[:256]
    np.testing.assert_allclose(values,check,rtol=0,atol=1e-12,equal_nan=False)
    return values.T


def measure(tables):
    data = {pair:[] for pair in PAIRS}
    for row in tables:
        table = tuple(F(float(v)) for v in row)
        vectors = tuple((v,) for v in table)
        single = {x: local(x,vectors) for x in ANCHORS}
        for pair in PAIRS:
            j = factor(pair,(table,table),(F(1,4),)*4)
            u = 8*sum(single[x] for x in pair)
            assert (j,u) == bounds(pair,table)
            assert 0 <= j <= u and (j == inf) == (u == inf)
            if j == inf:
                assert F(7,10) in pair and table[178] != table[179]
            data[pair].append((j,u))
    return data


def stats(rows):
    infinite = sum(j == inf for j,u in rows)
    zero = sum(j == 0 for j,u in rows)
    ratios = [u/j for j,u in rows if 0 < j < inf]
    assert len(ratios)+infinite+zero == len(rows)
    over = sum(16*r >= 25 for r in ratios)
    values = list(map(sqrt, ratios))
    desc = ' | '.join(f'{v:.6f}' for v in (min(values),median(values),max(values))) if values else '— | — | —'
    return f'{infinite} | {zero} | {len(values)} | {desc} | {over}', over, len(values)


def report():
    lines = []
    for mode in ('neural','analytic','base'):
        data = measure(decode(mode))
        summary, over, n = stats([item for rows in data.values() for item in rows])
        if mode == 'neural':
            decision = 'unresolved' if n == 0 else 'met' if 2*over > n else 'missed'
            headline = f'The neural material {decision} the strict majority criterion ({over} of {n} finite positive cases).'
        for (x,y), rows in data.items():
            assert len(rows) == 16
            lines.append(f'| {mode} | {float(x):.2f}, {float(y):.2f} | {stats(rows)[0]} |')
        lines.append(f'| {mode} | All | {summary} |')
    print('# Comparing roughness bounds on the calibration grid')
    print()
    print(headline if decision != 'unresolved' else 'No finite positive neural cases. The criterion is unresolved.')
    print()
    print('The [protocol](MaterialBoundPlan.md) compares the separate RMS bound with the exact '
          'factor for independent input changes. Ratios use only finite positive cases. '
          'The final column counts ratios of at least 1.25 before rounding.')
    print()
    print('| Method | Anchors | Infinite | Zero | Finite positive | Min | Median | Max | ≥1.25 |')
    print('|---|---|---:|---:|---:|---:|---:|---:|---:|')
    print(*lines,sep='\n')
    print()
    print('The exact decimal 0.70 lies at the threshold between codes 178 and 179. '
          'A jump there makes the proportional bound infinite even for bounded outputs. '
          'These worst cases use fixed coverage and shared synthetic sites. '
          'They give no estimate of typical drift or visibility.')
    print()
    print('Run `python scope/material_bound.py` to reproduce this report.')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    report()
