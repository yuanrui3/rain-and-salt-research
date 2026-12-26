from fractions import Fraction as Q
from report_table import render
from layout import ZERO

ok = ((2,1,0,Q(1,2)),False,[],ZERO,(.125,.25))
bad = ((3,0,0,Q(0)),True,[],ZERO,(.5,.125))
results = {(None,None):((0,2),[ok]*3,ZERO),
           (16,16):((1,1),[ok,bad,ok],ZERO)}
s = render(results,2)
assert 'None of the fully rounded' in s
assert '| Both 16 | 6 | 1 | 1 | 3 | yes | 0.000000000000000 |' in s
assert '| Both 16 | All | 0.500000000000 | 0.250000000000 |' in s
results[24,24] = ((0,2),[ok]*3,ZERO)
s = render(results,2)
assert 'used 9 bytes at 24 bits' in s
assert '| Both 24 | -2 | 2 | 1 | 0 | 1/2 | no |' in s
print('PASS table bytes, singleton failure, separate maxima and exact witness')
