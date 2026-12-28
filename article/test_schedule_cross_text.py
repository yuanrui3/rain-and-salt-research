from pathlib import Path
from itertools import combinations

base=Path(__file__).resolve().parent
def read(name):
    return (base/name).read_text()

first=read('ScheduleCrossFit.md')
second=read('ScheduleCrossWitness.md')
third=read('ScheduleCrossTriple.md')
bounds=[r.split() for r in read('schedule-cross.txt').splitlines()[1:]]
wins={r.split()[0]:r.split()[2] for r in read('schedule-cross-witness.txt').splitlines()[1:]}
expected=[]
for pair,row in zip(combinations(['endpoint','history','schedule','both'],2),bounds[:-1],strict=True):
    group,a,b,w,value,status,ids=row
    assert group==','.join(pair)
    assert (group in wins)==(status=='open')
    if status=='excluded':
        assert f'{float(value)*1e6:+.3f} millionths' in first
    else:
        assert ' with '.join(pair) in second
        if wins[group]!='-1':
            assert 'switching the choice on pair '+wins[group]+' ' in second
    expected.append('| '+' and '.join(pair)+' | '+('feasible' if group in wins else 'excluded')+' |')
assert read('schedule-cross-triple.txt')=='passing 0\nexcluded channels135\n'
assert [r for r in third.splitlines() if r.startswith('| ')][2:]==expected+['| history, schedule and both | excluded |']
assert '+0.167546 millionths' in third and 'at most two' in third
