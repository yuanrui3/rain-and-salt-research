"""Reconstruct two numerical paths to the existing training-group frost inputs."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
from unittest.mock import patch
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'penalties'))
import stages
import verify_stages as alt


def recover():
    with redirect_stdout(StringIO()):
        folds,scores,images = stages.pairs.predictions()
        design,groups,ref,_,_ = alt.study.inputs()
        independent = alt.study.crossfit(design,groups,ref)
    assert len(folds)==164 and int(folds[30])==3
    assert np.array_equal(folds,groups)
    out = {}
    for (arm,q,_,_),image in zip(scores,images[1:],strict=True):
        if arm not in ('main','both'):
            continue
        assert arm not in out
        observed = []
        original = stages.S.evaluate
        def capture(uv,frost,instance,gate,model,mode):
            observed.append((uv.copy(),frost.copy(),instance,gate.copy(),mode))
            return original(uv,frost,instance,gate,model,mode)
        with patch.object(stages.S,'evaluate',capture):
            stages.pipeline(q,image)
        # Match multiplication order in penalties/stages.py.
        t = np.minimum(np.maximum(0.,-q[...,0])/1.6,1.)
        continuous = .85*q[...,1]*t*t*(3.-2.*t)
        packed = np.floor(255*continuous+.5)/255
        mask = image[3].reshape(164,4,16)
        assert np.array_equal(mask,np.broadcast_to(mask[...,:1],mask.shape))
        m = mask[...,0]
        assert np.array_equal(m[:,:2],m[:,2:])
        assert continuous.shape==packed.shape==m.shape==(164,4)
        for call,signal in zip(observed,(continuous,packed),strict=True):
            uv,frost,phase,gate,mode = call
            assert phase==100 and mode=='neural' and np.array_equal(uv,image[0])
            assert np.array_equal(frost.reshape(164,4,16),np.repeat(signal[...,None],16,axis=2))
            assert np.array_equal(gate.reshape(164,4,16),mask)
        secondary = alt.fields(independent[arm],ref)
        s = alt.S.smooth((alt.S.packed(ref)[...,0]/255.-.04)/.90)[:,[0,1,0,1]]
        assert np.allclose(m,s,atol=1e-12,rtol=0)
        assert np.allclose(continuous,secondary['continuous_input'],atol=1e-12,rtol=0)
        assert np.array_equal(packed,secondary['byte_input'])
        out[arm] = ((continuous,packed,m),(secondary['continuous_input'],secondary['byte_input'],s))
    assert set(out)=={'main','both'}
    return out
