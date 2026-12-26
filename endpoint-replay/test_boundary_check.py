from fractions import Fraction as Q
from endpoint_bytes import M
from boundary_check import check_branch

cuts = [(Q(1,10),Q(1,9)),(Q(1,6),Q(1,5)),(Q(3,4),Q(4,5))]
steps = [[(0,'a','b')],[(1,'c','d')],[(0,'b','a'),(2,'e','f')]]
rows = [[(0,'a'),(1,'b'),(3,'a')],[(0,'c'),(2,'d')],[(0,'e'),(3,'f')]]
assert check_branch([M//2],cuts,steps,rows)==2
assert check_branch([],[],[],[[(0,'a')]])==0
for points,data in [([],rows),([M//10+1],rows),([M//2],[*rows[:2],[(0,'e'),(3,'g')]])]:
    try:
        check_branch(points,cuts,steps,data)
    except AssertionError:
        continue
    raise AssertionError('Invalid reconstruction accepted')
print('PASS exact lookup, repeated target, simultaneous changes and corruption')
