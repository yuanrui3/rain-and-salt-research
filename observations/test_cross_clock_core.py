"""Made-up states and lamp tensors only. Never load a fitted correction."""
from math import sqrt
from pathlib import Path
import sys
import numpy as np
from cross_clock_core import (ARMS,TIMES,close,continue_all,scalar,light_bank,
                              primary,independent,results,measure,sign)

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from transition.cell import advance


def invalid(fn):
    try:
        fn()
    except AssertionError:
        return
    raise AssertionError('mutation escaped the check')


def phase_test():
    # Initially frozen, melting, newly frozen, liquid and equilibrium.
    state = np.array([[[-1.,.2],[-.001,.5],[0.,0.],[.002,0.]],
                      [[.001,0.],[-1.,.8],[-.05,.4],[0.,0.]],
                      [[1.,0.],[0.,0.],[-1.,.1],[-2.,.4]]])
    e = np.array([[.2,.7,1440.,10.,4.,.6,.2,2.,1.,70.,.1],
                  [.5,.2,2400.,-8.,3.,0.,.2,8.,1.,80.,.5],
                  [1.,1.,1920.,0.,0.,0.,1.,0.,0.,100.,0.]])
    keep = state.copy()
    z = continue_all(state,e,advance)
    np.testing.assert_array_equal(state,keep)
    assert z[-1,0,1,0]>0 and z[-1,0,1,1]==0
    assert z[-1,1,0,0]<0 and z[-1,1,0,1]>0
    assert z[-1,0,0,0]<0 and z[-1,2,0,0]>0
    close(z[:,:,0:2],continue_all(state[:,:2],e,advance))
    # A wrong forcing assignment must fail against the scalar continuation.
    invalid(lambda:continue_all(state,e,lambda q,w,step:advance(q,w[::-1],step)))
    for seconds in TIMES:
        end = scalar(state[1,0],e[1],seconds)
        mid = scalar(state[1,0],e[1],seconds/3)
        close(end,scalar(mid,e[1],2*seconds/3))
    return z


def material(f,g,mode):
    # Fixed upward normal. Use one simple affine function per source.
    out = np.zeros((*f.shape,16,4))
    out[...,2] = 1
    out[...,3] = .1+(.6 if mode=='reference' else .7)*(f*g)[...,None]
    return out


def shade(mat):
    return mat[...,3,None]*np.array([.4,.6,.7,.9])


def analytic():
    # One synthetic pair. The observed lamp slopes are identical across schedules.
    # FR adds [4,2,-2,-4] to the signed late-minus-early difference.
    def fixture(slope,shift):
        y = np.zeros((5,1,4,16,4))
        y[:,0,0] = slope*np.arange(5)[:,None,None]
        y[:,0,2] = y[:,0,0]+shift
        return y
    target = np.zeros((1,16,4))
    banks = dict(main=fixture(0,2),both=fixture(1,1),
                 scaled=fixture(0,1),coarse=fixture(0,0))
    scores,pairs = results(banks,target)
    close(scores['both'][:,0],[1,1,1,sqrt(11),sqrt(11),1])
    close(scores['both'][:,1],[2.5]*6)
    close(scores['both'][:,2],[0,0,0,sqrt(10),sqrt(10),0])
    close(scores['main'][:,1],[1]*6)
    assert pairs['main'][1][:,0].tolist()==[False,False,False,True,True,False]
    assert not pairs['scaled'][1].any()
    assert [sign(x) for x in (-2e-12,-1e-12,0.,1e-12,2e-12)]==[-1,0,0,0,1]
    changed = banks['both'].copy()
    changed[:,:,2:4] = changed[:,:,[3,2]]
    invalid(lambda:close(primary(changed,target),scores['both']))


def main():
    analytic()
    z = phase_test()
    g = np.array([[0.,.25,0.,.25],[.5,.1,.5,.1],[1.,1.,1.,1.]])
    for precision in ('raw','byte'):
        images = light_bank(z,g,material,shade,precision,'neural')
        target = light_bank(z[:,:,:2],g[:,:2],material,shade,'byte','reference')[2]
        y = target[:,0]-target[:,1]
        close(primary(images,y),independent(images,y))
        v = measure(images)
        close(v['average'],(v['FR']+v['RF'])/2)
        close(v['average'],(v['FF']+v['RR'])/2)
        close(images[:,:,0][...,0][:,0],.04)
        results({arm:images.copy() for arm in ARMS},y)
    print('PASS invented clock, crossing, reversal, masked-site and label checks')


if __name__=='__main__':
    main()
