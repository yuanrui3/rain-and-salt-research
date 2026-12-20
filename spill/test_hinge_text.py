"""Trace the two published examples and restricted decisions to the archive."""
from pathlib import Path

HERE = Path(__file__).resolve().parent


def check(text,paper,lines):
    table = [x for x in text.splitlines() if x.startswith(('| All 164 |','| Omit 30 |'))]
    assert len(table)==4
    for j,row in enumerate(table):
        three = [s.split() for s in lines[1+3*j:4+3*j]]
        subset,channel,_,n = three[0][:4]
        assert all(v[3:5]==[n,n] and len(set(v[5:]))==1 for v in three)
        signs = [v[-1] for v in three]
        assert signs==(['mixed']*3 if channel=='continuous' else ['positive','mixed','mixed'])
        label = {'all':'All 164','omit30':'Omit 30'}[subset]
        signal = {'continuous':'Continuous','byte':'Eight-bit'}[channel]
        decision = 'higher' if signs[0]=='positive' else 'both'
        assert row==f'| {label} | {signal} | {n} | {decision} | both | both |'
    for i in (18,19):
        row = lines[i].split()
        assert row[:3]==['all','continuous','either']
        t,a,b,x,y,d = map(float,row[6:])
        assert (a,b)==(.18,.66)
        # Sufficient post hoc bound for keeping the sign after local smoothing.
        w = 1e-4
        assert w<t<1-w and abs(d)>(b-a)*w+1e-12
        assert 'at most 48 millionths' in text
        delta = f'{1e6*d:+.2f}'.replace('-','−')
        assert f'| {t:.6f} | {1e6*x:.2f} | {1e6*y:.2f} | {delta} |' in text
        assert f'{t:.6f}' in paper and delta in paper
    for i,scale,exp in ((20,1e8,'⁻⁸'),(22,1e6,'⁻⁶')):
        gap = float(lines[i].split()[4])
        assert f'{scale*gap:.3f} × 10{exp}'.replace('-','−') in text
    assert 'at most the first' in paper and 'slopes at 0.18 and 0.66' in paper


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    text = (HERE/'HingeResults.md').read_text()
    paper = (HERE.parent/'PAPER.md').read_text()
    lines = (HERE/'hinge.txt').read_text().splitlines()
    check(text,paper,lines)
    for token in ('422.40','820','at most 48','−68.01','5.784','at most the first','slopes at 0.18'):
        try:
            check(text.replace(token,'?'),paper.replace(token,'?'),lines)
        except AssertionError:
            continue
        raise AssertionError('missed '+token)
    print('Bend examples, restricted decisions and manuscript claims checked')
