"""Signed chord reconstruction after rounding endpoint intensities."""
import numpy as np
from score import observations
from geometry import close


def panels():
    r = np.sqrt(3)
    return dict(high=np.array([[3,0,4],[-3,0,4],[0,3,4]])/5,
                ring=np.array([[1,0,1],[-.5,r/2,1],[-.5,-r/2,1]])/np.sqrt(2),
                axes=np.array([[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1]]))


def decode(name, lights, data):
    p,q,r = data[...,0],data[...,1],data[...,2]
    if name == 'axes':
        out = np.stack([p-q,r-data[...,3],data[...,4]],axis=-1)
        close(out, data @ lights)
        return out, 3/255
    if name == 'high':
        out = np.stack([5*(p-q)/6,5*(2*r-p-q)/6,5*(p+q)/8],axis=-1)
    else:
        out = np.stack([(2*p-q-r)/3,(q-r)/np.sqrt(3),(p+q+r)/3],axis=-1)*np.sqrt(2)
    close(out,np.linalg.solve(lights,data.reshape(-1,3).T).T.reshape(data.shape))
    s = np.linalg.svd(lights,compute_uv=False)[-1]
    if name == 'ring':
        close(s,np.sqrt(3)/2)
    return out, np.sqrt(3)/(255*s)


def contrast(data):
    return data[:,::2]-data[:,1::2]


def evaluate(name, lights, a, b):
    assert a[...,2].min() > 1/np.sqrt(2)
    target = contrast(a)
    raw = np.maximum(0,a @ lights.T)
    close(decode(name,lights,contrast(raw))[0],target)
    levels = np.rint(255*raw)
    assert np.array_equal(levels,np.rint(255*np.maximum(0,b @ lights.T)))
    pred,bound = decode(name,lights,contrast(levels)/255)
    error = np.linalg.norm(pred-target,axis=-1)
    assert error.size == 5248 and error.max() <= bound+1e-12
    lost = ((pred==0).all(axis=-1) & (np.linalg.norm(target,axis=-1)>1e-12)).sum()
    return np.sqrt(np.mean(error**2)),error.max(),lost


def main():
    print('arm frost design rms maximum lost')
    wins = 0
    for arm,frost,a,b in observations():
        scores = {}
        for name,lights in panels().items():
            rms,maximum,lost = evaluate(name,lights,a,b)
            scores[name] = rms
            print(arm,frost,name,f'{rms:.9f}',f'{maximum:.9f}',lost)
        wins += scores['ring'] < scores['high']
    print('ring wins',wins)


if __name__ == '__main__':
    main()
