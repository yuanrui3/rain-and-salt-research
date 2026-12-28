"""Read the archived comparison independently of the scoring driver."""
from decimal import Decimal as D
from pathlib import Path
from cross_clock_table import validate

root = Path(__file__).resolve().parent
lines = (root/'cross-clock.txt').read_text().splitlines()
validate(lines)
article = (root/'CrossFittedClock.md').read_text()
scores = {}
for row in lines[1:49]:
    mode, arm, schedule, drift, error, copy = row.split()
    scores[mode, arm, schedule] = tuple(map(D, (drift, error)))
    assert (D(copy)>D('1e-12')) == (schedule in ('FR','RF'))
for mode in ('byte','raw'):
    for schedule in ('fixed','FF','RR','FR','RF','average'):
        for arm in ('main','scaled','coarse'):
            delta = tuple(a-b for a,b in zip(scores[mode,'both',schedule],
                                             scores[mode,arm,schedule], strict=True))
            good_drift = mode=='byte' and arm=='main' and schedule not in ('FR','RF')
            good_error = mode=='byte' and arm!='coarse' and schedule=='fixed'
            for value,good in zip(delta,(good_drift,good_error),strict=True):
                assert abs(value)>D('1e-12') and (value<0)==good
            if mode=='byte' and arm=='main':
                name = schedule.capitalize() if schedule.islower() else schedule
                x,y = (v*10**6 for v in delta)
                assert article.count(f'| {name} | {x:.4f} | {y:.4f} |')==1
a,b = (scores['byte','main',s][1]*10**6 for s in ('fixed','FF'))
assert f'from {a:.3f} to {b:.3f}' in article
