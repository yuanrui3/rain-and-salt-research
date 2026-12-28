"""Assemble audited arrays and report every frozen measurement comparison.

No data are loaded here. Callers supply the archived fit, verified labels,
the surface function, a linear lighting function and a continuation solver.
"""
from collections import Counter
import numpy as np
from cross_clock_core import ARMS,DESIGNS,close,sign,continue_all,light_bank,results

METRICS = ('drift','error','copy_drift')


def inputs(history,folds,design,ref,states):
    """Check the joint layout before scoring, including pair and fold order."""
    assert history.ndim==3 and history.shape[1:]==(5,11)
    n = len(folds)
    assert n>0 and len(history)==2*n and ref.shape==(n,2,2)
    assert design.shape==(n,4,15) and set(states)==set(ARMS)
    for x in (history,design,ref,folds,*states.values()):
        assert np.isfinite(x).all()
    for q in states.values():
        assert q.shape==(n,4,2)
    for q in [ref,*states.values()]:
        assert np.all((q[...,1]>=0)&(q[...,1]<=1))
        assert np.all(q[...,1][q[...,0]>=0]==0)
    np.testing.assert_array_equal(history[::2],history[1::2][:,[0,2,1,3,4]])
    assert np.all(history[::2,1,8]>0) and np.all(history[::2,2,8]==0)
    e = history[::2,3].copy()
    counts = Counter()
    for i,block in enumerate(e):
        key = int(block[2]),bool(history[2*i,1,3]<0)
        assert block[2] in (1440,1920,2400,2880,3360)
        assert folds[i]==counts[key]%4
        counts[key] += 1
    assert set(folds)==set(range(4))
    early,late = e.copy(),e.copy()
    early[:,2] -= 480
    late[:,2] = 480
    # Stored feature timing is the remaining duration after the intermediate call.
    np.testing.assert_array_equal(design[:,:,2:13],np.stack([early,early,late,late],axis=1))
    np.testing.assert_array_equal(design[:,:,13:],states['coarse'])
    return e


def evaluate(e,gate,ref,states,advance,material,shade):
    assert gate.shape==ref.shape[:2] and gate.shape==(len(e),2)
    assert np.all((gate>=0)&(gate<=1))
    before = [x.copy() for x in (e,gate,ref,*states.values())]
    target_states = continue_all(ref,e,advance)
    truth = light_bank(target_states,gate,material,shade,'byte','reference')[2]
    target = truth[:,0]-truth[:,1]
    repeated = np.tile(gate,(1,2))
    endpoints = {name:continue_all(states[name],e,advance) for name in ARMS}
    output = {}
    for precision in ('byte','raw'):
        banks = {name:light_bank(endpoints[name],repeated,material,shade,precision,'neural')
                 for name in ARMS}
        output[precision] = results(banks,target)
    for x,y in zip(before,(e,gate,ref,*states.values()),strict=True):
        np.testing.assert_array_equal(x,y)
    return output


def lines(output):
    yield 'precision arm clock drift error copy_drift'
    for mode,(scores,_) in output.items():
        for name in ARMS:
            for clock,row in zip(DESIGNS,scores[name],strict=True):
                yield ' '.join([mode,name,clock,*(f'{v:.15e}' for v in row)])
    yield 'precision control clock metric both_minus_control direction reversal'
    for mode,(scores,comparisons) in output.items():
        for control,(difference,reversal) in comparisons.items():
            close(difference,scores['both']-scores[control],1e-14)
            for i,clock in enumerate(DESIGNS):
                for j,label in enumerate(METRICS):
                    value = difference[i,j]
                    direction = {-1:'lower',0:'tie',1:'higher'}[sign(value)]
                    yield ' '.join([mode,control,clock,label,f'{value:.15e}',direction,
                                    'yes' if reversal[i,j] else 'no'])
