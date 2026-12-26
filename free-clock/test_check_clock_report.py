from check_clock_report import check
from clock_report import report
from fractions import Fraction as Q

def example(m):
    return (m,1,0,3,Q(4),Q(4))


counts = {m:('fits',2,example(m),None) for m in (2,3,4)}
peaks = {m:[((x,1,2,(3,4),(4,4)),(Q(2),Q(2)),None)
            for x in (m/10,(5-m)/10)] for m in (2,3,4)}
for row in [('over budget',10,example(2),None),
            ('blocked cell',1,example(2),(2,1,2,3,Q(4),Q(4))),
            ('fits',3,example(2),None)]:
    counts['All'] = row
    text = report(counts,peaks,10)
    check(text,10)
for x,y in [('fits | 3 | 8','fits | 3 | 9'),('All (−4)','All (−3)'),
            ('First limit','Blocked cell'),('attains these pooled radii','unknown')]:
    assert x in text
    try:
        check(text.replace(x,y,1),10)
    except AssertionError:
        continue
    raise AssertionError('Damaged clock report accepted')
print('PASS feasibility, hidden cell and pooled-witness corruption controls')
