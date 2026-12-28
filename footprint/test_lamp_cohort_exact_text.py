from pathlib import Path
from decimal import Decimal as D
from fractions import Fraction as F

root=Path(__file__).resolve().parent
def read(name):
    return (root/name).read_text()

assert __debug__
doc=read('LampCohortExact.md')
report=read('lamp-cohort-exact.txt').splitlines()
assert report[1].split()[1:]==['48','0','0','0','1']
assert f'{D(report[1].split()[0]):.4%}' in doc and '48 contributing terms' in doc
assert report[3]=='actual_margin 0'
q=F(report[2].split()[1])
assert F(18127586,10**10)<q<F(18127587,10**10)
assert '](LampCohortExact.md)' in read('LampCohortRadius.md')
rows=read('lamp-cohort-replay.txt').splitlines()
replay=read('LampCohortReplay.md')
assert rows[-2:]==['1e-13 1 1','1e-12 0 0']
assert '| 10⁻¹³ | Yes | Yes |' in replay
assert '| 10⁻¹² | Inconclusive | Inconclusive |' in replay
assert len(read('lamp-cohort-inputs.txt').splitlines())==13065
assert '13,065 archive rows' in replay
assert '](../footprint/LampCohortExact.md)' in read('../article/ShortPaper.md')
