import numpy as np
from cadence_changes import changes,direct

data = np.array([[[241,2],[11,1],[180,0]],
                 [[240,2],[10,1],[180,0]],
                 [[239,2],[10,1],[179,0]],
                 [[239,1],[10,0],[179,0]]])
groups = [(0,0,[(0,0,240),(1,0,10)]),
          (1,1,[(0,0,239),(2,0,179)]),
          (2,2,[(0,1,1),(1,1,0)])]
expected = ([{0,1},{0,2},{0,1}],[{1},{0},{0}])
assert changes(data[0],groups)==expected
for size in range(1,6):
    assert direct(np.arange(4),lambda t:data[t],size)==expected
print('Gate-only changes at concurrent times and variable batch boundaries passed')

from cadence_score import compare
rows = compare(expected[0],expected[0],2,(1,2),3)
assert rows[1]==(4,0,4,0,0)
assert rows[2]==(4,0,4,0,0)
try:
    compare(expected[0],expected[1],2,(1,2),3)
except AssertionError:
    pass
else:
    raise AssertionError('Mismatched reference accepted')
print('Known schedule summaries and mismatched reference checks passed')
