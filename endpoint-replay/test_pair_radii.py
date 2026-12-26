from math import sqrt
from pair_radii import checked_sites,verify_pair

x,y = (1.,0.,0.),(0.,1.,0.)
normals = {0:[x]*16,1:[x]*14+[y,(-1.,0.,0.)]}
values = checked_sites((normals,normals),0,1,0)
assert values[0]==(0.,0.,0.)
assert abs(values[14][0]-sqrt(2-sqrt(2)))<1e-14
assert abs(values[15][0]-sqrt(2))<1e-14
assert verify_pair((.25,),(.75,),1)==(.25,.25,.25)
for args in [((2.,0.,0.),x,0),((float('nan'),),(.5,),1), (x,y,2)]:
    try:
        verify_pair(*args)
    except ValueError:
        continue
    raise AssertionError('Invalid site accepted')
try:
    checked_sites((normals,{0:[y]*16,1:normals[1]}),0,1,0)
except ArithmeticError:
    pass
else:
    raise AssertionError('Evaluator conflict accepted')
print('PASS geometry control and evaluator conflicts')
