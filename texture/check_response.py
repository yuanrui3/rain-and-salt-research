"""Audit a response table without importing the scorer or regenerating data."""
from math import fsum,isfinite
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOL = 1e-12
PHASES = list(range(72814,72822))
CASES = [(t,c) for t in (2,10) for c in ('normal','roughness')]


def near(x,y):
    assert len(x)==len(y) and all(abs(a-b)<=TOL for a,b in zip(x,y))


def controls(text):
    out = {}
    for line in text.splitlines():
        r = line.split()
        if len(r)==7 and r[3] in ('full','offset'):
            k = int(r[0]),r[1],r[2],r[3]
            assert k not in out
            out[k] = float(r[4]),float(r[5])
    assert len(out)==72
    return out


def parse(text,prior):
    refs = controls(prior)
    lines = iter(text.splitlines())
    assert next(lines)=='step channel tile method E I wet cold A S'
    results = {}
    for step,channel in CASES:
        measured = {}
        for tile in [*PHASES,'mean']:
            for method in ['full','offset','difference']:
                row = next(lines).split()
                assert len(row)==10 and row[:4]==[str(step),channel,str(tile),method]
                vals = tuple(map(float,row[4:]))
                assert all(isfinite(x) for x in vals)
                assert [f'{x:+.17e}' for x in vals]==row[4:]
                E,I,L,R,A,S = vals
                near([A,A],[(L+R)/2,S+I/4])
                if method=='difference':
                    near(vals,[x-y for x,y in zip(measured[tile,'offset'],measured[tile,'full'])])
                else:
                    assert min(vals)>=0 and I/4-TOL<=A<=4*E+TOL
                    near(vals[:2],refs[step,channel,str(tile),method])
                if tile=='mean':
                    near(vals,[fsum(measured[p,method][k] for p in PHASES)/8 for k in range(6)])
                measured[tile,method] = vals
        differences = [measured[p,'difference'][4] for p in PHASES]
        low = sum(v< -TOL for v in differences)
        high = sum(v>TOL for v in differences)
        avg = measured['mean','difference'][4]
        decision = 'lower' if avg< -TOL else 'higher' if avg>TOL else 'tie'
        assert next(lines)==f'counts {step} {channel} {low} {8-low-high} {high} {decision}'
        results[step,channel] = measured,low,high,decision
    assert not list(lines)
    return results


def article(text,prior):
    results = parse(text,prior)
    answer = results[2,'normal'][-1]
    sentence = {'lower':'Offset had lower mean squared response error.',
                'higher':'Offset had higher mean squared response error.',
                'tie':'The methods tied within the decision tolerance.'}[answer]
    lines = ['# Defrost response within each weather order','',
             '**Primary comparison, two-second normals.** '+sentence,
             '',
             'We used the [response protocol](ResponsePlan.md) on 512 previously inspected synthetic training nights, eight tiles and 64 sites per tile. The full method stores sixteen maps. Offset uses three basis maps with a clear reference. The intervention combines idling with automatic defrost. The ten-second replay reuses the nights. All probes retain the [original corner alignment](OffsetResults.md). No other alignment is measured here.',
             '',
             '## Response error by method','',
             'A averages squared errors of the predicted action change over both weather orders. The two order columns below are differences in these squared errors, offset minus full. Normals use squared lengths of vector differences. Roughness uses squared scalar differences. Every entry is in the original squared units.',
             '',
             '| Step (s) | Channel | Full A | Offset A | ΔA | Δ wet first | Δ cold first |',
             '| --- | --- | ---: | ---: | ---: | ---: | ---: |']
    counts = []
    for step,channel in CASES:
        rows,low,high,decision = results[step,channel]
        E,I,L,R,A,S = rows['mean','difference']
        full,offset = (rows['mean',name][4] for name in ('full','offset'))
        lines.append(f'| {step} | {channel} | {full:.8e} | {offset:.8e} | {A:+.8e} | {L:+.8e} | {R:+.8e} |')
        counts.append(f'| {step} | {channel} | {S:+.8e} | {I/4:+.8e} | {low} | {8-low-high} | {high} | {decision} |')
    lines.extend(['','## How the response relates to the interaction','',
             'S measures the squared length of the average signed response error across the two orders. I measures the squared length of their difference. The identity ΔA = ΔS + ΔI/4 separates the component hidden by subtracting histories. Tile counts and decisions refer to offset relative to full on A with absolute tolerance 10⁻¹². Column values are rounded after the comparison.',
             '',
             '| Step (s) | Channel | ΔS | ΔI/4 | Lower | Tied | Higher | Pooled |',
             '| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |',*counts,'',
             'The [original interaction criterion](InteractionResults.md) failed. These [per-tile measurements](response.txt) address a different question that could not be settled from the [previous summaries](../heat-action/ActionBounds.md). This follow-up does not establish behavior on unseen nights, subjective visibility, effects of equal storage budgets or a cause for any difference.'])
    return '\n'.join(lines)+'\n'


if __name__=='__main__':
    print(article((HERE/'response.txt').read_text(),(HERE/'replay.txt').read_text()),end='')
