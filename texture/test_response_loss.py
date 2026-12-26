"""Controls with planted action and history errors, no replay data."""
from response_loss import measure,expanded,verify
import numpy as np


def run(p,t):
    a = measure(p,t)
    verify(a,expanded(p,t))
    return a


for errors,expected in [
    ([1,1,1,1],[1,0,0,0,0,0]),
    ([-1,1,-1,1],[1,0,4,4,4,4]),
    ([-1,1,1,-1],[1,16,4,4,4,0]),
    ([0,1,0,0],[.25,1,1,0,.5,.25]),
    ([0,0,1,0],[.25,1,0,1,.5,.25])]:
    p = np.array(errors).reshape(1,1,4,1)
    np.testing.assert_array_equal(run(p,p*0),expected)

rng = np.random.default_rng(705)
for c in (1,3):
    for _ in range(60):
        p,t = rng.random((2,5,7,4,c))
        if c==3:
            for a in (p,t):
                a /= np.linalg.norm(a,axis=-1,keepdims=True)
        result = run(p,t)
        swap = [2,3,0,1]
        np.testing.assert_allclose(run(p[:,:,swap],t[:,:,swap]),result[[0,1,3,2,4,5]],rtol=0,atol=1e-12)
        np.testing.assert_allclose(run(t,p),result,rtol=0,atol=1e-12)
        assert np.count_nonzero(run(t,t))==0
for corrupt in (t[:0],t[:,:,:3],t[0],t*np.nan,t[...,:2]):
    try:
        run(corrupt,corrupt)
    except ValueError:
        continue
    raise AssertionError('Invalid sample accepted')
print('PASS five planted contrasts, 120 matched arrays with symmetry checks and five invalid inputs')
