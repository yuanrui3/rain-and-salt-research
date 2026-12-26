from fractions import Fraction as Q
from mean_check import integrate

# First timestamp loses coverage and frost at once, then crosses the
# saturation plateau. Second changes with zero frost in the next bin.
initial = [(242,2),(59,0)]
groups = [(0,0,[(0,0,241),(0,1,1)]),(0,0,[(0,0,240)]),(0,0,[(1,0,58)])]
edges = [Q(k,16) for k in (0,1,7,8,10,16)]
table = {242*256+2:2,241*256+1:1,240*256+1:1,59*256:0,58*256:0}
assert integrate(edges,groups,initial,table,2)==[Q(4,16),Q(1,16)]
try:
    integrate(edges,groups[::-1],initial,table,2)
except AssertionError:
    pass
else:
    raise AssertionError('Invalid byte order accepted')
print('Separate timestamp integration, joint transitions and gate plateaus passed')
