from fractions import Fraction as F
from compatibility_score import tally
rows = [(0,0,0,0),(0,0,1,1),(5,5,5,6),(5,F(21,4),5,6)]
assert tally(rows,False,2) == (4,[4,3,3,2,2,1,2,1],('no',1))
assert tally(rows,True,2) == (4,[4,2,3,1,2,0,2,0],('no',1))
print('Both directions of invented counts and energies passed.')

from itertools import product
from compatibility import compatible
from compatibility_check import possible, summarize, verify

for x,y in product([0,F(1,2),1,2,216,F(867,4)],repeat=2):
    for i,j in product(range(218), (0,1,2,215,216,217)):
        assert compatible((x,y),(i,j)) == possible(x,y,i,j)
assert summarize(rows,False,2) == ([(3,4),(2,3),(1,2),(1,2)],'no',1)
assert summarize(rows,True,2) == ([(2,4),(1,3),(0,2),(0,2)],'no',1)
print('Checked 47,088 target and source combinations by contrast inequalities.')

from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch
import compatibility_score

# Match the published marginal totals with invented inputs. Keep every
# starting contrast zero, making nonzero forward drift incompatible.
def invented(doubles,singles,cancelling):
    data = [(10,10,12,10)]*doubles+[(10,10,11,10)]*singles
    data[0:0] = [(10,10,11,11)]*cancelling
    return data+[(10,10,10,10)]*(164-len(data))


records = {'main':invented(0,23,17),'both':invented(1,30,18)}
stream = StringIO()
with patch.object(compatibility_score,'inputs',return_value=records), redirect_stdout(stream):
    compatibility_score.report()
report = stream.getvalue()
assert 'was missed.' in report
verify(records,report)
for bad in (report.replace('was missed.', 'was met.'),report.replace('0/34','1/34')):
    try:
        verify(records,bad)
    except AssertionError:
        continue
    raise AssertionError('Altered report accepted')
print('Invented end-to-end report passed and two mutations failed as required.')

# Change only the sub-code position of one early reading on single-step
# records. All four codes, hence all published code totals, are unchanged.
shifted = {method:[(F(41,4),10,11,10) if r==(10,10,11,10) else r
                   for r in data] for method,data in records.items()}
for method in records:
    for before,after in zip(records[method],shifted[method]):
        assert [int(F(x)+F(1,2)) for x in before] == [int(F(x)+F(1,2)) for x in after]
stream = StringIO()
with patch.object(compatibility_score,'inputs',return_value=shifted), redirect_stdout(stream):
    compatibility_score.report()
assert 'was met.' in stream.getvalue()
verify(shifted,stream.getvalue())
print('Identical byte records admit opposite compatibility decisions.')
