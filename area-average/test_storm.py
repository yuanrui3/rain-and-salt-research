"""Invented light measurements. No learned inputs or storm calculations."""
import numpy as np
from storm_scores import direction, contrast, scores, close


def test():
    y = np.zeros((2,4,16,12))
    ref = np.zeros((2,2,16,12))
    y[:,2,::2] = 1
    y[:,2,1::2] = -1
    d,_ = contrast(y,ref)
    assert (d[:,::2]==1).all() and (d[:,1::2]==-1).all()
    values,var = scores(y,ref)
    close(values['resolved','plane'][0],[1,2**-.5,.5])
    close(values['pooled','outside'][0],[0,0,0])
    assert var['plane']==1
    y[:,2]=1
    ref[:,0]=.5
    values,var = scores(y,ref)
    assert var['outside']==0
    close(values['pooled','outside'][0],[1,.5,0])
    # Add a common change to both histories without changing their contrast.
    y[:,2:] += 7
    close(scores(y,ref)[0]['resolved','plane'][0],[1,.5,0])
    y[:] = 0
    close(scores(y,ref)[0]['pooled','1'][0],[0,.5,.5])
    y[:,1] = 2
    y[:,3] = 1
    d,e = contrast(y,ref)
    assert np.all(d==1) and np.all(e[:,0]==-2.5) and np.all(e[:,1]==-1.5)
    assert [direction(x) for x in (-2e-9,-1e-9,0,1e-9,2e-9)]==['down','tie','tie','tie','up']
    rng = np.random.default_rng(35)
    a,b = rng.random(y.shape),rng.random(ref.shape)
    x,_ = scores(a,b)
    z,_ = scores(a[:,[1,0,3,2]],b[:,::-1])
    for key in x:
        close(x[key][0],z[key][0])
    print('PASS cancellation, common change, signs, orientation, target and RMS checks')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    test()
