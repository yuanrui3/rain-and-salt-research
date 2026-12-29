"""Direction checks at the absolute and step-sensitivity boundaries."""
from fractions import Fraction as F
import numpy as np
from direction import classify, interaction
from check_direction import sign

tol = 1e-12
x = np.array([-2*tol,-tol,0.,tol,2*tol])
assert ''.join(classify(x)) == '-000+'
assert ''.join(sign(F(k,10**12)) for k in range(-2,3)) == '-000+'
assert ''.join(classify(np.array([.25]*5), np.array([0.,.125,.375,.5,.625]))) == '0++00'
assert ''.join(sign(F(1,4), F(k,8)) for k in (0,1,3,4,5)) == '0++00'
# Same interaction, three different meanings for the individual actions.
z = np.array([[[.5,.25],[.75,.25]], [[.25,.75],[.25,.5]], [[.25,.375],[.5,.375]]])
np.testing.assert_array_equal(interaction(z), [.25]*3)
assert classify(z[:,:,1]-z[:,:,0]).tolist() == [['-','-'],['+','+'],['+','-']]
np.testing.assert_array_equal(interaction(z[:,::-1]), [-.25]*3)
np.testing.assert_array_equal(interaction(z[:,:,::-1]), [-.25]*3)
print('PASS strict thresholds, signs and three meanings of the same interaction')

# Sites have opposing vector errors. Averaging before scoring hides both.
from contrast import error
surface = np.zeros((1,2,2,64,4))
surface[...,2] = 1.
surface[...,3] = .5
surface[0,0,1,::2] = (.8,0.,.6,.75)
surface[0,0,1,1::2] = (-.8,0.,.6,.25)
baseline = surface[:,::-1].copy()
difference = interaction(surface)-interaction(baseline)
np.testing.assert_allclose(error(difference), [[.5,2*np.sqrt(.8)]], atol=1e-12, rtol=0)
assert abs(difference.mean(axis=1)[0,3]) < 1e-12
assert np.linalg.norm(difference.mean(axis=1)[0,:3]) < error(difference)[0,1]
print('PASS sitewise roughness and vector errors before averaging')
