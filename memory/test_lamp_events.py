import numpy as np
from lamp_events import sweep,H

z = np.zeros((1,4))
s = np.array([[1.,-1.,0.,0.]])
c = np.array([[.5,0.,0.,0.]])
for pair in ((z,z),(s,c),(c,c)):
    low,t,avg,_ = sweep(pair,pair)
    assert abs(low)+abs(avg)<1e-13
low,t,avg,at = sweep((s,z),(z,c))
assert abs(low+.25)+abs(t)+abs(avg-.375)<1e-13
assert abs(at(H)-1)<1e-13
low,t,avg,_ = sweep((z,z),(s,z))
assert abs(low+1)+abs(t+H)+abs(avg+.5)<1e-13
print('PASS lamp events, cancellation, boundary and hidden reversal')
