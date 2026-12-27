"""Inputs are four paths × two schedules × pairs × two histories × sites × channels."""
import numpy as np

PATHS = ('FF','CF','FC','CC')
TIE = 1e-9


def classify(loss):
    """Rows are the ten-second, two-second and continuous comparisons."""
    loss = np.asarray(loss, dtype=float)
    if loss.shape != (3,4) or not np.isfinite(loss).all() or np.any(loss < 0):
        raise ValueError('expected three sets of four nonnegative losses')
    repaired = loss[:,[2,1]]
    saves = loss[:,3,None] - repaired
    for j, name in enumerate(('prefix','suffix')):
        if np.all(saves[:,j] > TIE) and np.all(repaired[:,1-j]-repaired[:,j] > TIE):
            return name, saves
    return 'neither', saves


def norm(x):
    return np.sqrt(np.sum(x*x,axis=-1))


def measure(paths, reference):
    """Site- and pair-weighted errors. Reference shape is pairs × histories × sites × channels."""
    y = np.asarray(paths, dtype=float)
    ref = np.asarray(reference, dtype=float)
    if (ref.ndim != 4 or ref.shape[1] != 2 or min(ref.shape) < 1
            or y.shape != (4,2,*ref.shape)
            or not np.isfinite(ref).all() or not np.isfinite(y).all()):
        raise ValueError('invalid paths or reference')
    endpoint = norm(y-ref).mean(axis=(2,3,4))
    contrast = y[:,:,:,0]-y[:,:,:,1]
    error = contrast-(ref[:,0]-ref[:,1])
    paired = norm(error).mean(axis=3)
    delta = paired[1]-paired[2]
    counts = np.stack([(delta < -TIE).sum(1), (delta > TIE).sum(1),
                       (abs(delta) <= TIE).sum(1)],axis=1)
    drift = np.sqrt((norm(contrast[:,1]-contrast[:,0])**2).mean(axis=(1,2)))
    p,s = error[1:3]
    i = error[3]-p-s
    def inner(a,b):
        return np.sum(a*b,axis=-1).mean(axis=(1,2))
    terms = np.stack([inner(p,p),inner(s,s),inner(i,i),2*inner(p,s),
                      2*inner(p,i),2*inner(s,i)],axis=1)
    np.testing.assert_allclose(terms.sum(1),inner(error[3],error[3]),atol=1e-11,rtol=1e-9)
    return endpoint, paired.mean(axis=2), drift, counts, terms
