"""Scores and cross-checks for paired histories and two update schedules."""
import numpy as np

PROBES = {'plane':slice(0,8),'outside':slice(8,12)}
PROBES.update({str(i+1):slice(i,i+1) for i in range(12)})


def direction(x):
    if not np.isfinite(x):
        raise ValueError('nonfinite score')
    return 'up' if x>1e-9 else 'down' if x < -1e-9 else 'tie'


def close(a,b,tol=1e-14):
    np.testing.assert_allclose(a,b,atol=tol,rtol=0)


def contrast(y,target):
    wet,dry,late_wet,late_dry = np.moveaxis(y,1,0)
    early = wet-dry
    late = late_wet-late_dry
    baseline = target[:,0]-target[:,1]
    return late-early,np.stack([early-baseline,late-baseline],axis=1)


def scores(y,target):
    if y.shape[1:]!=(4,16,12) or target.shape!=(len(y),2,16,12):
        raise ValueError('wrong number of schedules, histories, sites or lamps')
    d,e = contrast(y,target)
    per_site = np.mean((d-d.mean(axis=1,keepdims=True))**2,axis=1)
    # Alternate order of subtraction. Start with each endpoint residual
    # against the same fixed history under both schedules.
    error = y.reshape(len(y),2,2,16,12)-target[:,None]
    signed = error[:,:,0]-error[:,:,1]
    across = error[:,1]-error[:,0]
    alt_d = across[:,0]-across[:,1]
    close(alt_d,d)
    close(signed,e)
    result = {}
    for label in ('resolved','pooled'):
        if label=='resolved':
            drift,residual = d,e
            a,b = alt_d,signed
        else:
            drift,residual = d.mean(1),e.mean(2)
            a,b = alt_d.sum(1)/16,signed.sum(2)/16
            close(contrast(y.mean(2),target.mean(2))[0],drift)
            close(contrast(y.mean(2),target.mean(2))[1],residual)
        for group,s in PROBES.items():
            def ms(x):
                return np.mean(x[...,s]**2)
            squared = np.array([ms(drift),ms(residual),ms(residual.mean(1))])
            close(squared[1],squared[2]+squared[0]/4)
            def rms(x):
                v = x[...,s].ravel()
                return np.sqrt((v@v)/len(v))
            first = np.sqrt(squared)
            other = np.array([rms(a),rms(b),rms((b[:,0]+b[:,1])/2)])
            close(first,other,1e-12)
            result[label,group] = first,other
    variance = {}
    for group,s in PROBES.items():
        variance[group] = per_site[:,s].mean()
        close(result['resolved',group][0][0]**2,
              result['pooled',group][0][0]**2+variance[group])
    return result,variance
