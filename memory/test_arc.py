import numpy as np
from arc import integral

z = [0]*4
x = [1,0,0,0]
cases = [(z,z,0),(z,x,.5),(x,z,.25),([1,1,0,0],z,0),
         ([1,-1,0,0],z,.5),(x,x,.75+1/(2*np.pi))]
for a,b,want in cases:
    assert abs(integral(a,b)-want)<1e-14
print('PASS angular integral fixtures')
