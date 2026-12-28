from pathlib import Path
from decimal import Decimal as D

HERE=Path(__file__).resolve().parent
def read(name):
    return (HERE/name).read_text()
def row(cells):
    return '| '+' | '.join(cells)+' |'

assert __debug__
data=read('lamp-cohort.txt').splitlines()
summary={r[0]:r for r in map(str.split,data[1:14])}
assert len(summary)==13
doc=read('LampCohort.md')
assert [k for k,r in summary.items() if int(r[3])==201]==['7','10','mix']
for k,r in summary.items():
    assert int(r[4])==0 and sum(map(int,r[8:11]))==201
    if k in ('4','6','7','10','mix'):
        label='Equal mixture' if k=='mix' else f'Lamp {k}, {r[1]}°'.replace('-','−')
        if k=='10':
            label+=' at azimuth −90°'
        assert row([label,r[3],r[7],r[8]]) in doc
mix=data[-2].split()
assert mix[:2]==['phase100','mix'] and mix[-1]=='9'
for n in mix[2:6]:
    assert f'{abs(D(n)):.8f}' in doc
shift=read('LampCohortShift.md')
lines=[line.split() for line in read('lamp-cohort-shift.txt').splitlines()[1:]]
for group,label in [('all','All 201'),('original','Phase 100')]:
    a,b,c=[r for r in lines if r[0]==group]
    assert a[3:6]==['0']*3 and b[2:]==c[2:]
    assert row([label,f'{int(c[2]):,}',f'{int(c[3]):,}',c[5],c[7]+' → '+c[8],
                f'{D(c[9]):.8f}',f'{D(c[10]):.8f}']) in shift
assert f'{D(lines[2][-1]):.4%}' in shift and lines[2][6]=='83'
assert '](LampCohort.md)' in read('BoundaryPhase.md')
assert '](../footprint/LampCohortShift.md)' in read('../article/ShortPaper.md')
