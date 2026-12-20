"""No shader imports. Verify the two diagnostic switches independently."""
import numpy as np
from readout import evaluate


def fake(x,g,model):
    result = np.zeros(x.shape+(16,4))
    result[...,2] = 1.
    result[...,3] = .09+(x*g)[...,None]*(1 if model=='reference' else .5)
    return result


def test():
    x = np.zeros((1,2,2))
    x[0,0,1] = 1/512
    b,g = np.zeros_like(x),np.zeros_like(x)
    out = evaluate(x,b,g,fake)
    assert len(out)==16
    for (byte,opened,model,channel),(branch,response) in out.items():
        signal = opened and not byte and channel=='rough'
        target = (1 if model=='reference' else .5)/512 if signal else 0
        assert response==target and abs(branch-target/np.sqrt(2))<1e-15
    bad = g.copy()
    bad[0,0,1] = 1.
    for values in ((x,x,g),(x,b,bad),(x,b,g[:,:,:1]),(x,b,g-1)):
        try:
            evaluate(*values,fake)
        except ValueError:
            continue
        raise AssertionError('invalid readout accepted')


if __name__=='__main__':
    test()
    print('PASS controlled frost and gate switches')
