"""Verify archived order distinctions and action floors on an integer grid."""
from fractions import Fraction as F
from math import fsum,isclose,isfinite
from pathlib import Path

HERE = Path(__file__).resolve().parent


def parse(lines):
    assert len(lines)==9
    tag,n,levels,bits,cost,indices = lines[0].split()
    cuts = list(map(int,indices.split(','))) if indices!='-' else []
    assert tag=='table' and cuts==sorted(set(cuts))
    assert all(1<=x<=65536 for x in cuts)
    assert (len(cuts),len(cuts)+1,len(cuts).bit_length(),len(cuts)*16)==tuple(map(int,(n,levels,bits,cost)))
    tag,*values = lines[1].split()
    assert tag=='changes' and len(values)==3
    changed = list(map(int,values))
    assert all(0<=x<=1024 for x in changed)
    rows = {}
    passed = len(cuts)<=31
    for j,step in enumerate((2,10)):
        for k,name in enumerate(('grid','extra','fixed')):
            time,kind,count,*cols = lines[2+3*j+k].split()
            assert (int(time),kind)==(step,name) and 0<=int(count)<=512
            losses = tuple(map(float,cols))
            assert len(losses)==3 and all(isfinite(x) and x>=0 for x in losses)
            assert int(count)>0 or not any(losses)
            rows[step,name] = int(count),*losses
        for k in range(4):
            grid,extra,fixed = [rows[step,g][k] for g in ('grid','extra','fixed')]
            assert isclose(grid+extra,fixed,rel_tol=0,abs_tol=1e-12)
            if k:
                passed &= fixed-grid>1e-12
    assert lines[-1]==('decision pass' if passed else 'decision fail')
    return cuts,changed,rows,passed


def audit(nights,endpoints,path,result):
    cuts,changes,rows,_ = result
    levels = sorted({F(x) for pair in nights for h in pair for x in h})
    mids = [32768*(levels[k-1]+levels[k]) for k in path]
    def codes(x):
        # Half ties go to the next integer, including near saturation.
        v = F(x)*65536
        i = int(v)+int(v-int(v)>=F(1,2))
        return i,sum(x<=i for x in mids),sum(x<=i for x in cuts)
    coded = [[list(map(codes,h)) for h in pair] for pair in nights]
    assert changes==[sum(a[k]!=b[k] for pair in coded for a,b in pair) for k in range(3)]
    for j,step in enumerate((2,10)):
        raw,fixed,adapted = [{i for i,(a,b) in enumerate(coded) if a[j][k]==b[j][k]}
                             for k in range(3)]
        assert adapted==raw and raw<=fixed
        for key,group in (('grid',raw),('extra',fixed-raw),('fixed',fixed)):
            count,frost,*_ = rows[step,key]
            assert count==len(group)
            def charge(i):
                (x,y),(u,v) = endpoints[j][i]
                return abs((F(x)-F(u))-(F(y)-F(v)))/2
            exact = fsum(charge(i) for i in group)/len(nights)
            assert abs(exact-frost)<=1e-12


def report(result):
    cuts,changes,rows,passed = result
    verdict = 'passed' if passed else 'failed'
    table = ['| Step | Collision source | Pairs | Frost | Roughness | Normal change |',
             '|---|---|---:|---:|---:|---:|']
    for step in (2,10):
        for key,title in [('grid','Already on grid'),('extra','Added by fixed table'),('fixed','Fixed total')]:
            num,*losses = rows[step,key]
            table.append(f'| {step} s | {title} | {num} | '+' | '.join(f'{x:.9g}' for x in losses)+' |')
    before = sum(rows[s,'fixed'][0] for s in (2,10))
    after = sum(rows[s,'grid'][0] for s in (2,10))
    return f"""# Separating rounding losses from table losses

The fixed table merged {before} weather-order pairs across both solver steps. The adapted table merged {after}, exactly those already indistinguishable after rounding. The [joint test](RecoveryPlan.md) **{verdict}**. It required at most 31 cuts and a reduction greater than 1e−12 in all six lower bounds.

The adapted table uses {len(cuts)} cuts, {len(cuts)+1} levels and {len(cuts).bit_length()} bits per label. Storing the positive cut positions minus one takes {len(cuts)*16} bits with a known count. Every reading first goes through the same zero-offset grid with 16 fractional bits, including the endpoint 1.

## What is left of the error bound?

""" + '\n'.join(table) + f"""

For each of 512 synthetic training nights we compare the change from parking to idling with automatic defrost under opposite weather orders. If those orders have the same code, one prediction must cover both. The [triangle inequality](README.md) charges half the difference between the two responses on a collision, with zero contribution elsewhere. We divide by all 512 nights. Surface columns also average 64 analytic material sites per night. The first row of each step is the bound for both the grid and the adapted table.

## Replay stability

Out of 1,024 individual histories, {changes[0]} changed grid reading when the solver step changed from two to ten seconds. The numbers changing label were {changes[1]} for the fixed table and {changes[2]} for the adapted table. The adapted table minimizes cuts for this particular separation task. It does not minimize label changes.

The [archive](recovery.txt) lists the integer cut positions before subtracting one. A disjoint interval check verified the minimum count. An independent evaluator checked the surface terms. We reproduced the earlier floor-bin controls separately. Choosing thresholds used both replays of the training readings and no future responses. Lower bounds alone cannot establish accuracy for a learned predictor or a new storm.

Run `python -B memory/recovery_score.py` and `python -B memory/test_recovery_report.py`.
"""


if __name__=='__main__':
    print(report(parse((HERE/'recovery.txt').read_text().splitlines())),end='')
