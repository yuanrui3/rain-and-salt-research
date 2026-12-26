"""Artificial ties, signed arithmetic and an affine rounding counterexample."""
from offset_codes import byte, encode, effect, categories, direct
import numpy as np

assert [byte(x,0) for x in (-1,0,1)]==[0,128,255]
assert [byte(x,3) for x in (0,.5,1)]==[0,128,255]
z = np.zeros((2,2,4,4),dtype=np.uint8)
z[1,0,0,3] = 255
z[0,1,0,3] = 255
z[0,0,1,1] = 255
z[1,1,1,1] = 255
z[0,0,2,:] = 1
delta = effect(z)
assert delta[0,3]==-510 and delta[1,1]==510
for mask in (np.ones(4,bool),np.array([True,False,True,False])):
    assert categories(delta,mask)==direct(z,mask)
assert categories(delta,np.ones(4,bool))==(1,1,1,1)
f = np.zeros((2,2,1,4))
f[:,:,0,3] = [[0,1/512],[1/512,2/512]]
assert effect(encode(f))[0,3]==1
print('Half ties, widened differences, categories and affine rounding passed.')
