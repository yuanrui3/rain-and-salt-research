"""Plumbing checks with four made-up branches only."""
from pathlib import Path
import sys
import numpy as np
from replay_paths import collect, aligned
from metrics import measure
from trace_check import scalar_boundaries
from test_metrics import scalar
from test_trace_check import fixture
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from shelter import check as surface
from transition.cell import advance
from integration.audit import propagate


def run():
    _,z,e,*_ = fixture('FF','target')
    z[2:] = [.8,0.]
    e[:,:,0] = .4
    e[:,:,1] = .8
    e[:,:,3] = -.5
    e[:,:,4] = 1.
    e[:,:,5] = .05
    e[:,:,6] = .4
    e[:,:,7] = 2.
    e[:,:,9] = 72.
    e[:,:,10] = .12
    for fine,coarse in ((10,3600),(2,3600),(0,3600),(10,60)):
        paths,ref,traces,mids,ends,gate = collect(surface,advance,z,e,fine,coarse)
        assert len(traces)==9 and set(mids)=={'F','C'}
        assert np.any(gate==0) and np.any(gate>0)
        assert set(paths)=={'rough','normal','ice','rime','packed','continuous'}
        for k,y in paths.items():
            assert y.shape[:4]==(4,2,2,2)
            for actual,expected in zip(measure(y,ref[k]),scalar(y,ref[k]),strict=True):
                np.testing.assert_allclose(actual,expected,atol=1e-11,rtol=1e-9)
        if fine==2:
            assert scalar_boundaries(propagate,z,e,traces,list(range(4)))==32
            traces['CF','late'].steps[4][3][3,1] += .001
            try:
                scalar_boundaries(propagate,z,e,traces,[3])
            except AssertionError as exc:
                assert 'branch 3 step 4' in str(exc)
            else:
                raise AssertionError('missed coarse-start suffix corruption')
    # A single byte mismatch is fatal even below the state tolerance.
    x = np.array([[-.8-1e-12,4/17]])
    y = np.array([[-.8+1e-12,4/17]])
    try:
        aligned(surface,x,y,'near threshold')
    except ValueError as exc:
        assert 'bytes' in str(exc)
    else:
        raise AssertionError('missed byte flip')
    print('PASS four configurations, 36 simulated paths, scalar checks and byte mismatch rejection')


if __name__=='__main__':
    run()
