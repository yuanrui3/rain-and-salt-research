import numpy as np
from predicted_replay import check,summarize,support_changes

assert check(255,217) and not check(255,218)
assert check(0,0) and not check(0,1)
rows = [(0,0,0,0),(255,217,2,1),(255,0,0,0),(0,217,2,1),(0,0,0,0)]
assert summarize(rows)==(4,1,3,2,2)
assert summarize(rows[:2])==(2,0,'-',0,'-')
assert support_changes(np.array([[0,1,1,1],[3,4,4,3]]))==3
print('Admissibility, inconsistent but valid records and schedule indexing passed.')
