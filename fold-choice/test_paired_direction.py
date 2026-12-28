"""Small archive controls only."""
if not __debug__:
    raise SystemExit('Enable assertions')
from pathlib import Path
from io import StringIO
from contextlib import redirect_stdout
from paired_direction import read,report,sign,classify

here=Path(__file__).resolve().parent
base=here

def reject(f,*args):
    try:
        f(*args)
    except (ValueError,AssertionError):
        return
    raise AssertionError('invalid report accepted')

assert __debug__
assert [sign(s) for s in ('-0.000000001001','-0.000000000999','0.000000000999','0.000000001001')]==[-1,0,0,1]
for v in ('0.000000001000','-0.000000001000'):
    reject(sign,v)
assert [classify(r) for r in ((1,1),(-1,-1),(-1,1),(0,1))]==['rise','fall','mixed','tie']
draw=(base/'feature-draw.txt').read_text()
omit=(base/'feature-omit.txt').read_text()
cells,veto=read(draw,omit)
with redirect_stdout(StringIO()) as log:
    report(cells,veto)
assert log.getvalue()==(here/'paired-direction.txt').read_text()
for old,new in [('18024 1 ','18024 0 '),('0.000093746733','0.000000001000'),
                ('joint 2 9 5','joint 2 9 4'),('0.001515540116','0.001915540116')]:
    assert draw.count(old)==1
    reject(read,draw.replace(old,new),omit)
for old,new in [('18024 0 continuous_rough -1 47 -','18024 0 continuous_rough -1 164 -'),
                ('18024 0 continuous_rough -1 47 -','18024 0 continuous_rough 1 47 -'),
                ('18024 0 continuous_rough -1 47 -\n',''),
                ('18034 1 continuous_normal -1 12,73,77,111,131 58','18034 1 continuous_normal -1 12,73,77,111,131 12'),
                ('18034 1 continuous_normal -1 12,73,77,111,131 58','18034 1 continuous_normal -1 12,73,77,111,131 -')]:
    assert omit.count(old)==1
    reject(read,draw,omit.replace(old,new))
print('PASS report, tie boundaries, labels and nine targeted faults')
