import numpy as np
from heat_material_score import differences,score

# Only one site at one stamp changes, with no component divisor.
n = np.zeros((4,2,2,3))
r = np.zeros((4,2,2))
n[1,1,0] = (3,4,0)
r[1,1,0] = .5
mask,floors,errors = differences(n,r)
assert mask.tolist()==[[False,False],[False,True]]
assert floors==[1.25,.125] and errors==[[0.,0.],[2.5,.25]]
for shared in (False,True):
    b = np.array([[0,0,50],[0,100,250],[0,0,50],[0,100,250]])
    if shared:
        b[3] = b[2]
    codes = np.stack((np.full_like(b,255),b*0,b),axis=-1)
    _,_,count,dec = score(b/255.,np.ones_like(b),codes,True,shared)
    assert count.tolist()==[0,2 if shared else 0]
    for ratio,label in dec:
        assert (ratio,label)==((2.,'above') if shared else (0.,'below'))
print('Invented one-site errors, exact replay and shared control passed')
