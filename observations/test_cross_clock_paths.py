"""Hold interpolated lighting scores to independent analytic and permutation checks."""
from itertools import product
from pathlib import Path
import sys
import numpy as np
from cross_clock_core import TIMES,close,continue_all,primary,independent,measure

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from transition.cell import advance


def boundary_cases():
    cases = list(product((-8.,0.,7.),(0.,.2),(.1,.9),(0.,1.),(0.,6.),(0.,2.)))
    e = np.array([[off,fetch,2400,air,4,sun,.35,wind,rain,87,.12]
                  for air,sun,off,fetch,wind,rain in cases])
    q = np.tile([[-1.,.4],[-1e-5,.8],[0.,0.],[1e-5,0.]],(len(e),1,1))
    observed = continue_all(q,e,advance)
    assert observed.shape==(5,96,4,2)
    assert np.any(observed[:,:,1,0]>0) and np.any(observed[:,:,3,0]<0)
    # A direct, independent composition check with a different partition.
    for i,t in enumerate(TIMES):
        w = np.repeat(e,4,axis=0)
        w[:,2] = t/3
        z = q.reshape(-1,2)
        for _ in range(3):
            z = advance(z,w,0)
        close(z,observed[i].reshape(-1,2))
    # Use a constant positive heat flux to place a melt boundary at 120 seconds.
    w = np.array([[0.,0.,1.,0.,0.,.5,0.,0.,0.,0.,0.]])
    t = 120.
    z = np.array([[-112/85*t/3600,.5]])
    w[:,2] = t
    # With floating point close to a crossing inspect both sides explicitly.
    for dt,icy in [(-.001,True),(.001,False)]:
        w[:,2] = t+dt
        end = advance(z,w,0)
        assert (end[0,0]<0)==icy and (end[0,1]>0)==icy


def symmetry():
    rng = np.random.default_rng(1297)
    x = rng.random((5,7,4,16,4))
    y = rng.random((7,16,4))
    original = primary(x,y)
    close(original,independent(x,y))
    # Exchange histories, including the reference, and keep schedule labels.
    close(original,primary(x[:,:,[1,0,3,2]],-y))
    # An identical time-dependent perturbation on the two histories cancels.
    close(original,primary(x+rng.random((5,7,1,16,4)),y))
    idx = rng.permutation(7)
    sites = rng.permutation(16)
    close(original,primary(x[:,idx][:,:,:,sites],y[idx][:,sites]))
    close(original[[0,2,1,4,3,5]],primary(x[::-1],y))
    # Swapping the early and late endpoint states does not preserve which endpoint is copied.
    swapped = primary(x[:,:,[2,3,0,1]],y)
    close(original[[0,1,2,4,3,5],:2],swapped[:,:2])
    zero = np.zeros_like(x)
    zero[0,2,0,4,0] = 1.
    observed = measure(zero)
    assert [np.count_nonzero(z) for z in observed.values()]==[0,1,0,1,0,1]


if __name__=='__main__':
    boundary_cases()
    symmetry()
    print('PASS 1920 invented continuation states, threshold, symmetry and lamp impulse')
