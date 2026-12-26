"""A forecast with alternating changes and a wholly silent other branch."""
from fractions import Fraction as Q
from solve import solve
cuts = [(Q(i,6),Q(i,6)) for i in range(1,6)]
path = [{(0,k%2)} for k in range(5)]
assert solve(path,(0,1),1,cuts,6)==(3,5,0,2,None)
assert solve(path,(0,1),1,cuts,7)==(3,0,0,3,None)
assert solve(path,(0,1),1,cuts,1)==(3,0,4,None,(1,0,5,4,1,0,5))
assert solve(path,(0,1),0,cuts,6)==(None,5,0,6,None)
assert solve(path,(0,1),0,cuts,7)[:4]==(None,0,0,None)
assert solve([], (0,1),0,[],1)==(1,0,0,1,None)
print('PASS simultaneous grid, packing and edge certificates')
