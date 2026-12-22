"""Invented assessment and rejection cases."""
from chord_report import report

header = 'step heights0 heights1 heights2 heights3 collisions identical static reversed unattainable'
raw = header+'\n2 5 6 7 8 7 1 2 3 1\n10 64 64 64 64 6 2 2 2 0'
checks = [[1,2,3,1],[2,2,2,0]]
assert '1 of 7' in report(raw,checks)
for bad in (raw.replace('5 6','4 6'),raw.replace('7 1 2','6 1 2'),
            raw.replace('3 1','2 2'),raw.replace('10 64','2 64')):
    try:
        report(bad,checks)
    except AssertionError:
        continue
    raise AssertionError('invalid archive accepted')
print('PASS synthetic chord table and corruption controls')
