from offset_light import energy, lamps, margin
import numpy as np

vectors = np.array([[0,0,0],[1,2,-3],[.1,-.5,.6],[-1,0,1]])
lights = np.stack(list(lamps()))
np.testing.assert_allclose(lights.T@lights/8,np.diag(energy(np.eye(3))),atol=1e-15)
np.testing.assert_allclose(energy(vectors),np.mean((vectors@lights.T)**2,axis=1),atol=1e-15)
assert abs(sum(energy(np.eye(3)))-1)<1e-15
assert abs(margin(np.array([.6,0,.8]))-.2/np.sqrt(2))<1e-15
for bad in ([0,0,0],[0,0,-1],[1,0,0],[1/np.sqrt(2),0,1/np.sqrt(2)]):
    try:
        margin(np.array(bad))
    except ValueError:
        continue
    raise AssertionError('Invalid lighting accepted')
print('Synthetic cap moments and front-light exclusions passed.')
