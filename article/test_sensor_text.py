"""Check the fallback comparison against both score reports."""
from pathlib import Path

root = Path(__file__).resolve().parents[1]
contact = root/'contact'
paper = (root/'article/ShortPaper.md').read_text()
sensor = (contact/'ActionSensor.md').read_text()
fallback = (contact/'ActionFallback.md').read_text()
obs = [r.split() for r in (contact/'action-sensor-checked.txt').read_text().splitlines()]
alt = [r.split() for r in (contact/'action-fallback.txt').read_text().splitlines()]
for seed in ('142','251'):
    a,b = [r for r in obs if r[:2]==['support',seed]]
    assert a[2]=='A' and b[2]=='N'
    n = list(map(int,b[3:7]))
    assert sum(n)==9424000
    rates = [f'{float(x[-1]):.4%}' for x in (a,b)]
    assert '| '+' | '.join([seed,*[f'{v:,}' for v in n],*rates])+' |' in sensor
    rules = [r for r in alt if r[:2]==['rule',seed]]
    assert [r[2] for r in rules]==['prior','center','box','privileged']
    for r in rules:
        correct,wrong,tied = map(int,r[3:6])
        assert correct+wrong+tied==n[-1]
        assert abs((wrong+tied/2+n[1]+n[2]/2)/sum(n)-float(r[-1]))<1e-13
    cells = [f'{float(x[-1]):.4%}' for x in rules]
    assert '| '+' | '.join([seed,*cells])+' |' in fallback
    assert cells[0]==rates[-1] and all(c in paper for c in cells[::2])
    assert f'{n[-1]/sum(n):.2%}' in paper
losses = [r for r in obs if r[0]=='loss']
assert len(losses)==24
fractions = [float(r[-1])/float(r[9]) for r in losses]
assert f'{min(fractions):.1%} to {max(fractions):.1%}' in sensor
assert min(float(r[12]) for r in losses)<0<max(float(r[12]) for r in losses)
for r in losses:
    assert r[3:6]==['1','1','0' if r[2].endswith('level') else '1']
    s, = [t for t in alt if t[:3]==r[:3]]
    assert s[11:]==['1']+['-1','1','-1']*3
    assert abs(float(s[3])-float(r[9]))<1e-15
assert '../contact/ActionFallback.md' in paper
