"""Scalar wave replay and an unclipped difference criterion."""
from math import tau,sin,cos,tanh,floor
import numpy as np
from patch_transfer import freeze,target,matches,patterns,UV,MODES,P,N,load_model
from patch_read import I,J


def scalar(model,mode,p):
    phases = np.random.default_rng(p).random(4)*tau
    z = np.empty((N,P),int)
    for i,(u,v) in enumerate(UV):
        angles = [tau*(a*u+b*v)+t for (a,b),t in zip(((3.1,1.7),(-1.9,5.7),(7.9,-2.3),(6.4,8.2)),phases)]
        c = list(map(cos,angles))
        s = list(map(sin,angles))
        for x in range(N):
            f = x/255
            if mode=='neural':
                h = s+c+[2*f-1]
                for j in '123':
                    h = [float(b)+sum(float(w)*v for w,v in zip(col,h)) for col,b in zip(model['w'+j].T,model['b'+j])]
                    if j!='3':
                        h = list(map(tanh,h))
                d = h[2]
            else:
                height = .44*c[0]-.32*c[1]+.18*c[2]+.26*c[3]
                d = .68*tanh(3.2*height+1.8*f-.9)+.22*c[2]*s[0]
            z[x,i] = floor(255*(.09+f*(.42+.16*min(1.5,max(-1.5,d))))+.5)
    return z


if __name__=='__main__':
    model = load_model()
    frozen = freeze(model)
    choices = [(tuple(range(P)),(1<<P)-1)]+sum(frozen.values(),[])
    for p in (0,142,251):
        for mode in MODES:
            t = target(model,mode,p)
            z = scalar(model,mode,p)
            np.testing.assert_array_equal(t[:,:,3],z)
            assert 0<z.min() and z.max()<255
            q = np.pad(z,((1,1),(0,0)),mode='edge')
            f = np.stack([q[i:i+N] for i in range(3)],axis=2)
            d = f[J]-f[I]
            m = patterns(t,1)[:,3:]
            for s,v in choices:
                a = d[:,s,:]
                clean = (a==0).all(axis=(1,2))
                local = (np.abs(a)<=2).all(axis=(1,2)) & (a==a[:,:,:1]).all(axis=(1,2))
                shared = local & (a==a[:,:1,:]).all(axis=(1,2))
                assert np.all(~clean|shared) and np.all(~shared|local)
                for key,b in zip(('clean','shared','local'),(clean,shared,local)):
                    np.testing.assert_array_equal(matches(m,key,v),b)
                    if p==0 and (s,v) in frozen[key]:
                        assert not b.any()
