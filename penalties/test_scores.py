"""Exercise signed responses, packing and RMS on small constructed inputs."""
from contextlib import redirect_stdout
from io import StringIO
from math import sqrt
import numpy as np

import study
import packing


def close(x,y):
    np.testing.assert_allclose(x,y,rtol=0,atol=1e-13,equal_nan=False)


def signed_and_packed():
    # Early wet/dry, late wet/dry. The true order contrast has opposite sign.
    state = np.array([[[0.,0.],[-.8,1.],[-.8,1.],[-1.6,1.]]])
    truth = np.array([[[-1.6,1.],[-.8,1.]]])
    surface = study.SURFACE
    ref = surface.packed(truth)
    gate = surface.smooth((ref[...,0]/255.-.04)/.90)
    target = study.material(ref[...,2],gate,'neural')
    with redirect_stdout(StringIO()):
        error, drift, _ = study.score('fixture',state,truth,truth,gate,target,
                                      np.array([True]))
    close(error['ice'],[[.8,.8]])
    close(error['ice_order'],[[1.6,1.6]])
    close(drift['ice'],0.)
    # Equal raw response in both schedules. The rounded late response
    # is one code more negative. Subtracting bytes must not wrap.
    raw = np.array([[0.,17/40,17/40,17/20]])
    codes = surface.packed(state)[...,2].astype(float)
    close(codes,[[0,108,108,217]])
    close(255*packing.quantize(raw),codes)
    close(packing.drift(raw),0.)
    close(packing.drift(codes),-1.)
    close(packing.quantize(packing.drift(raw)),0.)


def normals():
    # One active site among sixteen. Both normal vectors have unit length.
    field = np.zeros((1,4,16,3))
    field[...,2] = 1.
    field[0,:,0,1] = np.array([-5,5,5,-5])/13
    field[0,:,0,2] = 12/13
    close(study.norm(field),1.)
    close(packing.drift(field)[0,0],[0.,20/13,0.])
    close(packing.drift(study.norm(field)),0.)
    close(study.decomposition(field)[1],5/13)
    close(packing.loop_rms(field),5/13)


def omission():
    # Fixed pairs. The mean magnitude falls while the quadratic score rises.
    def drift(values):
        cells = np.zeros((len(values),4,1,1))
        cells[:,2,0,0] = values
        return study.decomposition(cells)[1]
    lower = [-3,3,-3]
    higher = [1,0,6]
    close(drift(lower),3.)
    close(drift(higher),sqrt(37/3))
    assert drift(higher)>drift(lower) and np.mean(np.abs(higher))<np.mean(np.abs(lower))
    assert drift(higher[:-1])<drift(lower[:-1])


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    signed_and_packed()
    normals()
    omission()
    print('PASS signed order error, rounding boundary, normal vectors and fixed omissions')
