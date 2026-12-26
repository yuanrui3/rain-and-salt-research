from math import cos,sin
import numpy as np
from batch_loss import batch,verify_one,distances

rng = np.random.default_rng(232)
trials = 0
for normal in (False,True):
    for scale in (1e-7,.0001,.003,.2,1):
        angles = rng.random((25,16))*scale
        angles[:,0] = 0.
        d = 2*np.sin(angles/2) if normal else angles
        cap = 2*np.sin(angles.max()/4) if normal else d.max()/2
        p = np.linspace(0,1,len(d))
        codes = {str(k):np.floor(p*k+.5)/k for k in (1,15,255)}
        out = batch(d,p,codes,cap,normal)
        for name,(loss,x,y) in out.items():
            for i,j in np.ndindex(angles.shape):
                t = angles[i,j]
                a,b = ((1.,0.,0.),(cos(t),sin(t),0.)) if normal else (0.,t)
                q = .5 if name=='Midpoint' else codes.get(name,p)[i]
                radius = (2 if normal else 1) if name=='Free' else cap
                verify_one(a,b,q,radius,normal,x[i,j],y[i,j])
                trials += 1
            if name=='Free':
                z = p[:,None]*(1-p[:,None])*d*d
                expected = 2*z/(1+np.sqrt(1-z)) if normal else z
                np.testing.assert_allclose(loss,expected,atol=1e-15,rtol=1e-13)
for bad in [([[.7]],[-.1],1,False),([[2.1]],[.5],2,True),([[1]],[.2],.3,False)]:
    try:
        distances(*bad)
    except (ValueError,ArithmeticError):
        continue
    raise AssertionError('Invalid cap problem accepted')
print('PASS',trials,'direct predictions and independent free risks')
