import numpy as np
from batch_loss import batch
from direct_risk import compare,normalize

rng = np.random.default_rng(773)
p = rng.random(51)
codes = {str(k):np.round(k*p)/k for k in (1,15,255)}
for normal in (True,False):
    for scale in (1e-8,1e-5,.01,.75):
        if normal:
            a = normalize(rng.normal(size=(len(p),16,3)))
            b = normalize(a+scale*rng.normal(size=a.shape))
            b[:,0] = a[:,0]
            gaps = np.linalg.norm(a-b,axis=-1)
            cap = 2*np.sin(np.arcsin(gaps.max()/2)/2)
        else:
            a = rng.random((len(p),16))
            b = np.clip(a+scale*rng.normal(size=a.shape),0,1)
            gaps = np.abs(a-b)
            cap = gaps.max()/2
        results = batch(gaps,p,codes,cap,normal)
        compare(a,b,p,codes,cap,normal,results)
        results['Oracle'][1][0,2] += .001
        try:
            compare(a,b,p,codes,cap,normal,results)
        except AssertionError:
            continue
        raise AssertionError('Corrupted endpoint distances accepted')
print('PASS 39168 Cartesian weighted predictions and eight corruptions')
