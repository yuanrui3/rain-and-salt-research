"""Match the numerical claims to the archived audit and circulation tables."""
from pathlib import Path
from decimal import Decimal as D

def read(name):
    return Path(__file__).with_name(name).read_text()

assert __debug__
a=read('CalibrationAudit.md')
summary=read('calibration-audit.txt')
assert summary.splitlines()==[
    'training combinations rows 96 24576',
    'evaluation combinations unique_uv rows_per_method 16 16384 65536',
    'shared_uv 0 shared_phase 0 shared_level 0 interpolated 4',
    'network_parameters 915 checked_scores 75',
    'neural 0.0492933 0.0007067 0.0011977']
for token in ['65,536','| 96 | 16 |','| 24,576 | 16,384 |','915-parameter','75 reported',
              '0.0492933°','0.0007067','0.0011977','ten-second steps','full coverage']:
    assert token in a

text=read('NormalField.md')
def rows(name):
    return [row.split() for row in read(name).splitlines()[1:]]
c=rows('normal-field.txt')
q=rows('normal-field-loops.txt')
assert len(c)==len(q)==32 and [r[:3] for r in c]==[r[:3] for r in q]
for mode,label in [('reference','Analytic target'),('neural','Archived network')]:
    s=[r for r in c if r[2]==mode]
    first,=[r[10] for r in s if r[:2]==['100','0.7']]
    peak=max(D(r[8]) for r in s)
    curl=max(D(r[4]) for r in s)
    count=sum(int(r[3]) for r in q if r[2]==mode)
    assert f'| {label} | +{first} | {peak} | {curl} | {count}/256 |' in text
assert max(D(r[5]) for r in c)==D('1.974070e-6') and '1.974070 × 10⁻⁶' in text
assert max(D(r[6]) for r in c)==D('1.9783e-8') and '1.9783 × 10⁻⁸' in text
assert max(D(r[4]) for r in q)<D('4.68e-13') and '4.68 × 10⁻¹³' in text
for token in ['target phase 100 at 0.15 index 7','network phase 103 at 0.70 index 5']:
    assert token in text
