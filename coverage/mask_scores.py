"""Coverage controls and contrasts. Cells are wet/dry early then wet/dry late."""
import numpy as np


def mask(code):
    x = np.asarray(code)
    if x.dtype != np.uint8:
        raise ValueError('coverage must use packed bytes')
    v = np.clip((x/255.-.04)/.90,0.,1.)
    return v*v*(3-2*v)


def counts(predicted,reference):
    if predicted.ndim!=2 or predicted.shape[1]!=4 or predicted.shape!=reference.shape:
        raise ValueError('expect four cells per pair')
    if not np.array_equal(reference[:,:2],reference[:,2:]):
        raise ValueError('schedule-dependent reference')
    p,r = mask(predicted),mask(reference)
    return tuple(int(v.sum()) for v in (
        predicted!=reference, p!=r, (p>0)&(r==0), (p==0)&(r>0), p[:,:2]!=p[:,2:]))


def validate(observed,code):
    expected = mask(code)
    if observed.shape!=expected.shape or not np.allclose(observed,expected,rtol=0,atol=1e-12):
        raise ValueError('wrong mask source')


def rms2(x):
    return np.mean(np.sum(x*x,axis=-1))


def scores(field,target):
    if (field.ndim!=4 or field.shape[1]!=4 or field.shape[-1] not in (1,3)
            or field.shape!=target.shape or not np.isfinite(field).all()
            or not np.isfinite(target).all()):
        raise ValueError('expected matched finite fields')
    if not np.array_equal(target[:,:2],target[:,2:]):
        raise ValueError('target changed with schedule')
    residual = field-target
    contrast = residual[:,::2]-residual[:,1::2]
    drift = contrast[:,1]-contrast[:,0]
    stats = (np.sqrt(rms2(drift)),np.linalg.norm(contrast,axis=-1).mean(),
             np.linalg.norm(residual,axis=-1).mean())
    return stats,drift


def attribution(r,p):
    if r.shape!=p.shape:
        raise ValueError('different site sets')
    g = p-r
    square = rms2(g)
    mixed = 2*np.mean(np.sum(r*g,axis=-1))
    if abs(rms2(p)-rms2(r)-square-mixed)>1e-10:
        raise ValueError('squared terms do not close')
    return square,mixed


def verdict(delta):
    if not np.isfinite(delta):
        raise ValueError('invalid comparison')
    return 'increase' if delta>1e-9 else ('reverse' if delta < -1e-9 else 'tie')
