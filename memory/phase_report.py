"""Verify zero-grid counts by integer arithmetic and render the alignment report."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODES = ('middle','upper')


def audit(nights,path,lines):
    readings = sorted({F(x) for pair in nights for arm in pair for x in arm})
    assert len(lines)==26
    rows = {}
    for line,(mode,b) in zip(lines,product(MODES,range(12,25)),strict=True):
        name,bits,passed,shifted,changes,merged,length,exists,always = line.split()
        assert (name,int(bits))==(mode,b)
        flags = int(passed),int(exists),int(always)
        assert all(i in (0,1) for i in flags)
        measure = F(length)
        assert 0<=measure<=1 and flags[2]<=flags[0]<=flags[1]
        assert (not flags[2] or measure==1) and (flags[1] or measure==0)
        # A common power-of-two denominator represents every reading and cut.
        d = max(1<<b,2*max(x.denominator for x in readings))
        assert d&(d-1)==0
        ticks = {x:int(d*x) for x in readings}
        step = d>>b
        cuts = []
        for j in path:
            lo,hi = ticks[readings[j-1]],ticks[readings[j]]
            cuts.append((lo+hi)//2 if mode=='middle' else hi)
        def label(i):
            return sum(c<=i for c in cuts)
        codes = {}
        for x,i in ticks.items():
            q,r = divmod(i,step)
            codes[x] = label(i),label(step*(q+int(2*r>=step)))
        delta = cross = loss = 0
        for u,v in nights:
            a,c = [[codes[x][1] for x in h] for h in (u,v)]
            delta += sum(codes[x][0]!=codes[x][1] for x in (*u,*v))
            cross += int(a[0]!=a[1])+int(c[0]!=c[1])
            loss += int(a[0]==c[0])+int(a[1]==c[1])
        assert (delta,cross,loss)==tuple(map(int,(shifted,changes,merged)))
        assert flags[0]==int(delta==0)
        rows[mode,b] = delta,cross,loss,measure,*flags[1:]
    assert rows['middle',24][-1]==1
    return rows


def report(rows):
    delta,cross,loss,measure,exists,always = rows['middle',16]
    result = 'failed' if delta else 'passed'
    verdict = ('Every phase worked.' if always else 'Some phases worked.' if exists
               else 'No phase preserved all labels.')
    table = []
    for name,title in zip(MODES,('Midpoints','Original upper readings'),strict=True):
        table.extend([f'## {title}','','| b | Shifted | Changes | Merged | Passing length | Any | All |',
                      '|---:|---:|---:|---:|---:|---|---|'])
        for b in range(12,25):
            a,c,m,f,e,g = rows[name,b]
            yes = ['no','yes']
            table.append(f'| {b} | {a} | {c} | {m} | {float(f):.9f} | {yes[e]} | {yes[g]} |')
        table.append('')
    return f"""# Does one alignment work for every reading?

**The 16 fractional bit test {result}.** With midpoint cuts and the ordinary zero offset, rounding shifted {delta} of 2,048 labels. Across solver steps {cross} of 1,024 histories had different codes. Of the 1,024 comparisons of weather order at a fixed step, {loss} lost their separation. {verdict}

The [earlier bound](MarginResults.md) required protection against every error up to half a spacing. The [grid experiment](PhasePlan.md) applies a single rounding rule to all 512 synthetic training nights. Both use the same five-bit table partition. The input precision b is separate from the bits stored per label.

The first three counts use zero offset. Shifted compares each reading to its own nominal label. Changes compares the two solver steps after rounding, including any existing differences. Merged counts losses of order separation. Before rounding those three counts were 0, 2 and 0.

Passing length measures the fraction of a full spacing over which all nominal labels survive. Any includes isolated offsets. All excludes even a single failing offset. Lengths are rounded to nine decimal places. The [archive](phase.txt) stores exact fractions and the zero-offset decision separately.

""" + '\n'.join(table) + """
The direct nearest-point check included each breakpoint and a point in every intervening arc. A separate integer replay verified the zero-offset counts. This is a sensitivity calculation on the same training readings. A uniform phase need not describe a device or a game, and a changed label need not cause visible error.

Run `python -B memory/phase_score.py` and `python -B memory/test_phase_report.py`.
"""


def read():
    from stable_score import load
    prior = (HERE/'changes.txt').read_text().splitlines()
    row, = [s for s in prior if s.startswith('31 ')]
    path = list(map(int,row.split()[-1].split(',')))
    return audit(load(HERE.parent,512)[0],path,(HERE/'phase.txt').read_text().splitlines())


if __name__=='__main__':
    print(report(read()),end='')
