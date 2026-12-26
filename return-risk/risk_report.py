"""Render the fixed risk comparison including every failure and unresolved case."""
from math import sqrt
from integrate import MODES
from weights_table import BITS
from decide_risk import interval


def label(name):
    return f'Bit {name}' if type(name)==int else name


def report(n,costs,eps,results):
    lines = ['# Average shading error under a peak constraint','',
             'The [protocol](Plan.md) averages squared error over initial heat, 721 observations and 16 sites. All gives the square root after equal weighting of the three forecast mean squares. Peak takes the maximum.','',
             f'The display has {n:,} changed coordinates across the three forecasts. Each code stream covers all of them. Shared bytes include the original 8,868 bytes of interval boundaries. Each cell still stores two bytes.','',
             '| Layout | Weight bytes | Shared bytes | Within 245,780 bytes |',
             '| --- | --- | --- | --- |',
             '| Midpoint | 0 | 8,868 | yes |']
    for b in BITS:
        total = costs[b]
        assert total==8868+(n*b+7)//8
        ok = 'yes' if total<=245780 else 'no'
        lines.append(f'| Bit {b} | {total-8868:,} | {total:,} | {ok} |')
    lines += ['| One heat | — | 245,780 | yes |','',
              'Oracle and Free use transition locations directly. Oracle retains the peak constraint. Free drops it. Neither has a finite weight stream in this comparison. One heat uses a separate partition and is the single-state control.']
    bound = 0.
    for j,(data,decisions,first) in enumerate(results):
        channel = ('Normal chord','Roughness')[j]
        lines += ['',f'## {channel}','','| Air (°C) | Prediction | Peak | RMS |','| --- | --- | --- | --- |']
        for m in (2,3,4,'All'):
            tag = -m if m!='All' else m
            for name in MODES:
                peak,mse = data[m][name]
                lo,hi = interval(mse,eps,j==0)
                bound = max(bound,hi-lo)
                lines.append(f'| {tag} | {label(name)} | {peak:.12f} | {sqrt(mse):.12f} |')
        lines += ['','| Width | Qualifies against Midpoint | Also beats One heat |','| --- | --- | --- |']
        for b in BITS:
            x,y = decisions[b]
            lines.append(f'| {b} | {x} | {y} |')
        lines += ['',f'Smallest qualifying width against Midpoint is **{first[0]}**. With the additional One heat comparison it is **{first[1]}**.']
    lines += ['',f'Total cut enclosure width is {float(eps):.6e}. The widest RMS interval due to this uncertainty spans {bound:.6e}. These diagnostics exclude floating-point roundoff.',
              '', 'Qualification requires the original display peak within 10⁻¹², the payload ceiling and an RMS decrease greater than 10⁻¹². Decisions use unrounded values. The uniform heat measure is hypothetical. The comparison does not predict perceived quality, random-access cost or the state for a later action.']
    return '\n'.join(lines)
