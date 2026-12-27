"""Expected squared drift from per-lamp threshold partitions."""
import numpy as np
from panel_quant import panels, contrast, decode
from score import observations


def variance(x, signs):
    # Last dimension is the list of endpoints using a common threshold.
    f = x-np.floor(x)
    cuts = np.sort(f,axis=-1)
    edges = np.concatenate((np.zeros_like(cuts[...,:1]),cuts,np.ones_like(cuts[...,:1])),axis=-1)
    # Use the lower boundary and strict comparison, avoiding midpoint rounding.
    active = f[...,None,:] > edges[...,:-1,None]
    residual = (active-f[...,None,:]) @ np.array(signs)
    return (np.diff(edges,axis=-1)*residual**2).sum(axis=-1)


def scores(field):
    ring = panels()['ring']
    x = 255*(field @ ring.T)
    assert x.min()>0 and x.max()<=255
    def rms2(chords):
        return np.mean(np.sum((chords[:,0]-chords[:,1])**2,axis=-1))
    original = rms2(contrast(field))
    default = rms2(decode('ring',ring,contrast(np.rint(x))/255)[0])
    x = np.moveaxis(x,1,-1)
    shared = variance(x,[1,-1,-1,1])
    separate = variance(x[...,:2],[1,-1])+variance(x[...,2:],[1,-1])
    w = np.sum(np.linalg.inv(ring)**2,axis=0)/255**2
    return np.array([original,default,original+(shared @ w).mean(),original+(separate @ w).mean()])


def main():
    print('arm frost raw default shared separate')
    for arm,frost,a,_ in observations():
        print(arm,frost,*(f'{v:.10f}' for v in np.sqrt(scores(a))))


if __name__ == '__main__':
    main()
