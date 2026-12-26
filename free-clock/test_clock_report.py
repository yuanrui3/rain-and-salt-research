from clock_report import report
from fractions import Fraction as Q

witness = (2,1,0,1,Q(4),Q(4))
counts = {m:('fits',2,witness,None) for m in (2,3,4,'All')}
peaks = {m:[((x,1,2,(3,4),(4,4)),(Q(2),Q(2)),None)
            for x in (m/10,(5-m)/10)] for m in (2,3,4)}
text = report(counts,peaks,10)
assert '| Normal chord | All (−4) | 0.400000000000 |' in text
assert '| Roughness | All (−2) | 0.300000000000 |' in text
assert text.count('fits | 2 | 4 |')==4 and 'attains' in text
for row in [('over budget',10,witness,None),('blocked cell',0,witness,witness)]:
    counts['All'] = row
    text = report(counts,peaks,10)
    assert 'unresolved' in text and 'attains' not in text
    assert ('> 10' if row[0]=='over budget' else 'Impossible') in text
print('PASS different channel winners, infeasibility and budget reporting')
