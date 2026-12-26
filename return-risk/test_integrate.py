from fractions import Fraction as Q
from math import cos,sin
import numpy as np
from integrate import compute,radius,crosscheck,combine

# An unequal-probability change, plus a different site fixing the cap.
f = {0:np.array([.2,.1]),1:np.array([.6,.7])}
rows = [(0,1,1.,.99,0,1,(1.,1.,252/255))]
control = {(1,0):Q(1,100)}
cap = radius(f,rows,False)
result = compute(f,rows,control,False,cap,2)
assert abs(cap-.3)<1e-15
assert abs(result['Midpoint'][1]-(.04+.09)/4)<1e-15
assert abs(result['Oracle'][1]-(.0108+.09)/4)<1e-15
assert abs(result['One heat'][1]-.01*(.16+.36)/4)<1e-15
assert result['Free'][0]>.5
total,decisions,first = combine([result]*3,cap,0,False,{1:55,4:59,8:300000})
assert first==('1','none') and decisions[8]==('no','no')
assert decisions[1]==('yes','no')
crosscheck(total,result)
normal = {i:np.array([(1.,0.,0.),(cos(angle),sin(angle),0.)]) for i,angle in enumerate((0.,.4))}
nr = radius(normal,rows,True)
assert abs(nr-2*sin(.1))<1e-14
data = compute(normal,rows,control,True,nr,2)
assert abs(data['Midpoint'][1]-nr**2/4)<1e-14
assert abs(data['One heat'][0]-2*sin(.2))<1e-14
assert data['Free'][1]<data['Oracle'][1]
try:
    crosscheck(result,data)
except ArithmeticError:
    pass
else:
    raise AssertionError('Mismatched evaluators accepted')
print('PASS scalar and spherical means, pooling, unchanged sites and nonqualifiers')
