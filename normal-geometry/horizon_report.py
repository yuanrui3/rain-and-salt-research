"""Audit both widths and prepare the report without recomputing the stream."""
from math import isfinite
from pathlib import Path


def check(condition):
    if not condition:
        raise ValueError('inconsistent horizon archive')


def close(a, b):
    check(abs(a-b) < 1e-13)


def label(a, b):
    return 'loss' if a > 1e-12 else 'win' if b < -1e-12 else 'unresolved'


def read(text):
    lines = iter(text.splitlines())
    def row(start, count, verdict=False):
        p = next(lines, '').split()
        check(p[:len(start)] == list(start) and len(p) == len(start)+count+int(verdict))
        v = tuple(map(float, p[len(start):len(start)+count]))
        check(all(map(isfinite, v)))
        return (*v, p[-1]) if verdict else v

    records = {}
    for width in ('5','0'):
        gap, first, second, lo, hi, result = row(('interval',width), 5, True)
        check(lo <= gap <= hi and min(first, second) >= 0)
        close((lo+hi)/2, gap)
        check(hi-gap <= min(first, second) + 1e-13)
        check(result == label(lo, hi))
        energies = [row(('energy',width,c), 2) for c in 'XYUV']
        check(min(map(min, energies)) >= 0)
        for a,b,c,d in zip(*energies):
            close(2*(a+b), c+d)
        sx, sy = [sum(r)/4 for r in energies[:2]]
        close(sx-sy, gap)
        axes = {}
        for c in 'xyz':
            for sign in '+-':
                axis = sign+c
                x,y,v,s = row(('axis',width,axis), 3, True)
                check(min(x,y) >= -1e-13 and lo-1e-13 <= v <= hi+1e-13)
                close(x-y,v)
                check(s == label(v,v))
                axes[axis] = (x,y,v,s)
            for j, mean in enumerate((sx,sy)):
                close((axes['+'+c][j]+axes['-'+c][j])/2, mean)
        records[width] = ((gap,first,second,lo,hi,result),axes)
    check(next(lines, None) is None)
    return records


def report(text):
    records = read(text)
    decision = records['5'][0][-1]
    opening = {
        'win': 'The numerical upper bound passed the primary test at 5 mm.',
        'loss': 'The primary test failed. The numerical lower bound indicated a loss at 5 mm for every hemisphere.',
        'unresolved': 'The primary test failed. At 5 mm the bounds left the comparison unresolved.'
    }[decision]
    out = ['# Does changing the lighting hemisphere reverse the compression decision?', '',
           '**'+opening+'** The [protocol](HorizonPlan.md) required the upper bound on Area minus Original to be strictly below −10⁻¹². We tested the analytic stamp at eight seconds at the original block placement only.', '',
           'Both streams store the same pair of normal fields in 672 bytes, including the scales. Area changes selector indices to reduce the filtered error in the signed normal difference. We leave the encoder fixed and compare each stream to the uncompressed stamp response under the same white diffuse lamp.', '',
           '## Bounds over every hemisphere', '',
           'Each entry measures a difference of mean squared errors or a bound on that difference. All values in the tables are multiplied by one million. Negative differences favour Area. The full-sphere value is the centre of each interval. We add and subtract the smaller radius separately at each of 165 sites before averaging. The last two numerical columns therefore use the mean of the minima.', '',
           '| Width | Full sphere | Mean B₁ | Mean B₂ | Lower | Upper | Bound decision |',
           '|---|---:|---:|---:|---:|---:|---|']
    def fmt(numbers):
        return ' | '.join(f'{x*1e6:.8g}' for x in numbers)
    for width,(bounds,_) in records.items():
        out.append(f'| {width} mm | {fmt(bounds[:-1])} | {bounds[-1]} |')
    out.extend(['', '## Six fixed hemisphere axes', '',
                'Each row averages over directions across one hemisphere. It does not represent an individual lamp. The 0 mm measurement uses the centre sample. A tie lies within 10⁻¹² of zero before scaling.', '',
                '| Width | Axis | Area | Original | Difference | Decision |',
                '|---|---|---:|---:|---:|---|'])
    remarks = []
    for width,(_,axes) in records.items():
        signs = set()
        for axis,(x,y,d,s) in axes.items():
            signs.add(s)
            tag = 'tie' if s == 'unresolved' else s
            out.append(f'| {width} mm | {axis} | {fmt((x,y,d))} | {tag} |')
        verdict = ('show opposite strict rankings' if {'loss','win'} <= signs
                   else 'do not demonstrate a reversal')
        remarks.append(f'At {width} mm the six axes {verdict}.')
    out.extend(['', ' '.join(remarks)+' Six directions cannot establish a universal ranking on their own.', '',
                '## Checks and limits', '',
                'The [angular decomposition](Horizon.md) and independent spherical polygon products agreed within the [specified tolerances](HorizonPlan.md). The replay checks both decoders, the original geometry scores, nine spatial weights, opposite hemispheres and the signed vector residual. The [archive](horizon.txt) also gives the linear and absolute-value energies for the two errors and their difference and sum.', '',
                'The hemispheres can point below the surface in this mathematical test. Only the clamped cosine controls whether a direction contributes. The [earlier twelve-lamp comparison](../hodge/RefineResults.md) used a different lighting law with gloss. Neither experiment measures perception or performance in a renderer.'])
    return '\n'.join(out)+'\n'


if __name__ == '__main__':
    print(report(Path(__file__).with_name('horizon.txt').read_text()), end='')
