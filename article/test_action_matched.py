"""Check separation and the matched comparison in the short paper."""
from pathlib import Path
from fractions import Fraction as F

root = Path(__file__).resolve().parents[1]
paper = (root/'article/ShortPaper.md').read_text()
note = (root/'contact/ActionMatched.md').read_text()
rows = [r.split() for r in (root/'contact/action-matched.txt').read_text().splitlines()]
codes = [r for r in rows if r[0]=='codes']
assert len(codes)==12
for j,label in enumerate(['251, 159 and 161','142, 68 and 81','251, 190 and 192']):
    errors = [F(codes[2*j+i][-1]) for i in (0,1,6,7)]
    assert '| '+label+' | '+' | '.join(map(str,errors))+' |' in note
    assert min(errors[2:])==0<max(errors[2:])
    assert errors[0]==errors[1] or min(errors[:2])==0
for setting in ('full','target'):
    for channel in ('level','roughness','normal'):
        record, = [r for r in rows if r[:4]==['count',setting,channel,'actual']]
        assert int(record[6])==0 and sum(map(int,record[4:]))==12
assert '../contact/ActionMatched.md' in paper and 'one material identified the state perfectly' in paper
