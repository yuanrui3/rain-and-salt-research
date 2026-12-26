"""A reachable lower bound may be strict despite a correct upper witness."""
from shade_analysis import support,compare
from differences import history
import numpy as np

a,b,c = (3,1),(2,1),(1,1)
steps = [[(0,a,b)],[(0,b,c)]]
rows = history([a],steps)
groups = [(0,0,[(0,0,2)]),(0,0,[(0,0,1)])]
allowed = support(rows,[a],[c],groups,lambda j,f:(j,f))
assert allowed==[{a,b,c}]
spans = [(0,0,1,{0:(a,b)}),(1,1,1,{}),(2,2,1,{0:(c,b)})]
def make(x):
    return {a:np.array([[0.]]),b:np.array([[1.]]),c:np.array([[x]])}

for x,status in ((.5,'Unresolved'),(1.,'Agreement')):
    actual = compare(steps,rows,spans,allowed,[make(x),make(x)])
    assert actual[3]==status and actual[2][0]==1
try:
    compare(steps,rows,spans,allowed,[make(.5),make(.4)])
except AssertionError:
    pass
else:
    raise AssertionError('Accepted divergent computations')
print('PASS strict and tight invented bounds with conflicting evaluator control')
