"""Score fixed terminal roughness tables only after the protocol is public."""
from collections import Counter
from fractions import Fraction as F
from math import isfinite
from pathlib import Path
from statistics import median
import sys

from shaded_window import word_count, prefix_count


def quantize(value,bits):
    v = float(value)
    if not isfinite(v) or not 0 <= v <= 1 or bits not in (8,12):
        raise ValueError('Expected unit roughness and eight or twelve bits')
    scale = (1<<bits)-1
    u = F(v)*scale
    code = int(u+F(1,2))
    near = abs(u-int(u)-F(1,2)) <= F(scale,10**12)
    num,den = v.as_integer_ratio()
    base,r = divmod(num*scale,den)
    assert code == base + (2*r >= den)
    assert near == (abs(2*r-den)*10**12 <= 2*scale*den)
    return code,near


def measure(row,bits):
    assert len(row)==256
    values,flags = zip(*(quantize(v,bits) for v in row))
    count = word_count(values)
    assert count == prefix_count(values) and 1 <= count <= 5559681
    return count,sum(flags)


def summarize(rows):
    counts,near = zip(*rows)
    assert len(counts)==16
    hist = Counter((n-1).bit_length() for n in counts)
    text = ', '.join(f'{b} bits × {hist[b]}' for b in sorted(hist))
    above = sum(k for b,k in hist.items() if b>15)
    return (f'{min(counts)} | {median(counts):.1f} | {max(counts)} | '
            f'{text} | {above} | {sum(near)}'),above


def report():
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scope'))
    from material_bound import decode
    identity = tuple(range(256))
    assert word_count(identity) == prefix_count(identity) == 32641
    print('# Exact history labels for a final roughness difference\n')
    print('The [protocol](ShadedPlan.md) uses 16 sites per row. Each site has a separate '
          'table and the same state-only baseline of 32,641 labels (15 bits). '
          'The last column counts entries within 10⁻¹² of a rounding boundary out of 4,096.\n')
    print('| Decoder | Output bits | Min labels | Median | Max | Fixed-width bits × sites | Above 15 | Near boundary |')
    print('|---|---:|---:|---:|---:|---|---:|---:|')
    for mode in ('neural','analytic','base'):
        tables = decode(mode)
        assert tables.shape == (16,256)
        for b in (8,12):
            text,above = summarize([measure(row,b) for row in tables])
            print(f'| {mode} | {b} | {text} |')
            if (mode,b) == ('neural',8):
                primary = above
    decision = 'met' if primary>8 else 'missed'
    print(f'\nThe eight-bit neural output {decision} the strict majority criterion ({primary} of 16 sites).')
    print('\nEach label describes a prescribed update sequence for any starting pair. '
          'Counts exclude the known decoder and do not measure file size, visual sensitivity '
          'or changes under natural weather.')
    print('\nRun `python contact/shaded_score.py` from the repository root.')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    report()
