from pathlib import Path
import sys
import numpy as np
from storage import delta,losses,ranking

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'contact'))
from offset_slope import encode_pair,decode_pair


def direction(x):
    return np.array([x,0.,1.])/np.hypot(x,1.)


h = 1/1016
v = np.tile(direction(0),(3,4,1,1))
v[0,0] = v[0,2] = direction(.01)
v[1,0] = direction(h/2)
v[2,0] = direction(h+1e-14)
v[2,1] = direction(h-1e-14)
stored = np.array([decode_pair(encode_pair(x,8),8) for x in v.reshape(-1,3)]).reshape(v.shape)
for values in (v,stored):
    assert not delta(values)[0].any()
    np.testing.assert_array_equal(delta(values[:,[2,3,0,1]]),-delta(values))
assert losses(delta(v),delta(stored))==(1,1,3)
assert [ranking(x) for x in (-2e-10,-1e-10,1e-10,2e-10)]==['decrease','tie','tie','increase']
print('Cancellation, lost and introduced drift, reversal and ties passed.')
