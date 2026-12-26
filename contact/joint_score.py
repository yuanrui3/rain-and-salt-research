"""Score stored vector contrasts per registered site under JointPlan.md."""
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP, localcontext
from fractions import Fraction as F
from itertools import product
from math import isfinite
from pathlib import Path
from statistics import median
import sys

from joint_observation import vector_count
from shaded_score import measure


def quantize(x,normal):
    v = float(x)
    span = 2 if normal else 1
    if not isfinite(v) or not 1-span<=v<=1:
        raise ValueError('Invalid channel')
    u = (F(v)+(span-1))*255/span
    code = int(u+F(1,2))
    margin = abs(u-int(u)-F(1,2))*span/255
    with localcontext() as ctx:
        ctx.prec = 1200
        z = (Decimal.from_float(v)+Decimal(span-1))*255/span
        assert code == int(z.to_integral_value(rounding=ROUND_HALF_UP))
        gap = abs(z-int(z)-Decimal('0.5'))*span
        assert (margin<=F(1,10**12)) == (gap<=Decimal('255e-12'))
        assert (margin==0)==(gap==0)
    return code,margin<=F(1,10**12),margin==0


def tuple_count(rows):
    increments = [tuple(y-x for x,y in zip(a,b)) for a,b in zip(rows,rows[1:])]
    active = [i for i,d in enumerate(increments) if any(d)]
    words = set()
    total = 1
    for k,i in enumerate(active):
        for j in active[k:]:
            word = tuple(increments[i:j+1])
            if word not in words:
                words.add(word)
                total += len(increments)-(j-i)
    return total


def labels(rows):
    totals = []
    for part in (slice(3,4),slice(0,3),slice(0,4)):
        group = [row[part] for row in rows]
        total = vector_count(group,255)
        assert total == tuple_count(group)
        totals.append(total)
    assert max(totals[:2])<=totals[2]<=5559681
    return tuple(totals)


def bits(n):
    return (n-1).bit_length()


def summary(results):
    assert len(results)==16
    extra = sum(bits(j)>max(bits(r),bits(n)) for r,n,j in results)
    lines = []
    for counts in zip(*results):
        hist = Counter(map(bits,counts))
        desc = ', '.join(f'{b} bits × {hist[b]}' for b in sorted(hist))
        lines.append(f'{min(counts)} | {median(counts):.1f} | {max(counts)} | {desc}')
    return lines,extra


def tables(mode):
    import numpy as np
    root = Path(__file__).resolve().parents[1]
    sys.path[:0] = [str(root/'materials'),str(root/'coverage')]
    from ice import evaluate
    from independent import shader
    uv = np.array(list(product((1,3,5,7),repeat=2)))/8
    f = np.arange(256)/255
    raw = evaluate(np.tile(uv,(256,1)),np.repeat(f,16),100,1,
                   mode='reference' if mode=='analytic' else mode).reshape(256,16,4)
    batch = np.zeros((164,4))
    batch.flat[:256] = f
    other = shader(batch,np.ones_like(batch),mode).reshape(-1,16,4)[:256]
    np.testing.assert_allclose(raw,other,atol=1e-12,rtol=0,equal_nan=False)
    return raw.transpose(1,0,2),other.transpose(1,0,2)


def score(mode):
    original,check = tables(mode)
    diag = [[0,0,0] for _ in range(4)]
    results = []
    for source,other in zip(original,check):
        rows = []
        for a,b in zip(source,other):
            row = []
            for c in range(4):
                value,near,tie = quantize(a[c],c<3)
                ref = quantize(b[c],c<3)[0]
                diag[c][0] += near
                diag[c][1] += tie
                diag[c][2] += value!=ref
                row.append(value)
            rows.append(tuple(row))
        assert len(rows)==256
        result = labels(rows)
        assert result[0]==measure(source[:,3],8)[0]
        results.append(result)
    return (*summary(results),diag)


def report():
    print('# Terminal differences in stored normals and roughness\n')
    print('The [protocol](JointPlan.md) compares fixed-width labels at each of 16 sites. '
          'Each observation uses eight bits per output channel.\n')
    print('| Decoder | Channels | Min labels | Median | Max | Bits × sites |')
    print('|---|---|---:|---:|---:|---|')
    summaries = {}
    for mode in ('neural','analytic'):
        lines,extra,diag = score(mode)
        summaries[mode] = extra,diag
        for channel,line in zip(('roughness','normal','joint'),lines):
            print(f'| {mode} | {channel} | {line} |')
    n = summaries['neural'][0]
    decision = 'met' if n>=9 else 'missed'
    print(f'\nThe neural comparison {decision} the strict majority criterion. '
          f'The joint width exceeded both separate widths at {n} of 16 neural sites '
          f'and {summaries["analytic"][0]} of 16 analytic sites.\n')
    print('Each row below covers 4,096 values. Near-boundary counts include exact ties. '
          'Disagreements compare rounded codes from two implementations of the same shader.\n')
    print('| Decoder | Channel | Near boundary | Ties | Disagreements |')
    print('|---|---|---:|---:|---:|')
    for mode,(_,diag) in summaries.items():
        for channel,(near,ties,diff) in zip(('x','y','z','roughness'),diag):
            print(f'| {mode} | {channel} | {near} | {ties} | {diff} |')
    print('\nThese counts concern exact differences of stored components at one site. '
          'They do not measure normal angles, visible error or game file size.')
    print('\nRun `python contact/joint_score.py` from the repository root.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    report()
