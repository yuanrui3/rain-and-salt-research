"""Check the short paper's measurement examples and links against archived scores."""
from pathlib import Path
from decimal import Decimal

root = Path(__file__).resolve().parents[1]
paper = (root/'article/ShortPaper.md').read_text()


def rows(name):
    return [s.split() for s in (root/name).read_text().splitlines()]


clock = rows('observations/cross-clock.txt')
error = {(r[1],r[2]):Decimal(r[4])*10**6 for r in clock[1:49] if r[0]=='byte'}
diff = {k:error['both',k]-error['main',k] for k in ('fixed','FF','average')}
assert diff['fixed']<0<min(diff['FF'],diff['average'])
assert all(error[a,'average']<error[a,'fixed'] for a in ('main','both'))
assert f"reduced mean absolute light response error by {-diff['fixed']:.3f} millionths" in paper
assert f"increased error by {diff['FF']:.3f} millionths" in paper
assert 'at 15, 85, 155 and 225 seconds' in paper
assert '48 ways' in paper and '41 times overall' in paper
fold = [r for r in rows('observations/sweep-folds.txt')[2:] if r[0]=='byte' and r[2]=='squared_drift']
assert {r[1] for r in fold}=={'main','scaled','coarse'}
assert all(r[3:7]==['48','48','0','0'] for r in fold)
assert 'seconds 2, 5 and 9 identified the final loss decision' in paper
assert 'none of the eleven sparse records' in paper
old, = [r for r in rows('contact/contact-read.txt') if r[:4]==['loss','signed','0','0']]
assert old[5]=='0' and old[8]=='2,5,9'
sparse = [r for r in rows('contact/contact-bias-loss.txt') if r[1:5]==['given','channel','sparse','0']]
assert len(sparse)==11 and all(int(r[5])>1 and 'censored' in r[6].split(',') for r in sparse)
for page in ('observations/CrossFittedClock','observations/SweepFolds','contact/ContactRead','contact/ContactBiasLoss'):
    assert '(../'+page+'.md)' in paper and (root/(page+'.md')).is_file()
