"""Visibility of the original matched weather effects after hard clipping."""
from pathlib import Path
from patch_drift import read,light,ARMS,np
from clip_sweep import RINGS,GAINS

BAND = 1e-10


def errors(y,t):
    contrast = y[:,:,0]-y[:,:,1]
    return contrast[:,1]-contrast[:,0],contrast-(t[:,:,0]-t[:,:,1]),y-t


def stats(y,t,g,prior):
    u = np.minimum(g*y,1)/g
    v = np.minimum(g*t,1)/g
    e = errors(u,v)
    assert np.all(np.abs(e[2])<=np.abs(y-t)+1e-14)
    # Subtract the excess from the *unclipped* signed error, separately
    # expanding the four endpoints for the drift check.
    a = np.maximum(y-1/g,0)
    b = np.maximum(t-1/g,0)
    d = a[:,1,0]+a[:,0,1]-a[:,0,0]-a[:,1,1]
    f = a-b
    for value,raw,loss in zip(e,prior,(d,f[:,:,0]-f[:,:,1],f)):
        np.testing.assert_allclose(value,raw-loss,rtol=1e-10,atol=1e-12)
    active = np.abs(prior[0])>BAND
    seen = np.abs(e[0])>BAND
    return rms(e),[int(z.sum()) for z in (g*y>=1,g*t>=1,active & ~seen,~active & seen)]


def rms(e):
    return np.array([np.mean(v*v)**.5 for v in e])


def sign(x):
    return (x>BAND).astype(int)-(x< -BAND).astype(int)


def run(archive):
    pred,ref = read()
    fields = {k:light(pred[k],'float')[...,1:] for k in ARMS}
    target = np.broadcast_to(light(ref,'float')[...,1:],(164,2,2,16,32))
    assert np.array_equal(target[:,0],target[:,1])
    for k,y in fields.items():
        assert y.shape==target.shape
        table = [line.split() for line in archive.splitlines() if line.startswith('float 1 '+k+' ')]
        assert len(table)==1
        np.testing.assert_allclose(rms(errors(y,target)),list(map(float,table[0][3:])),atol=5.1e-11,rtol=0)
        assert not errors(np.repeat(y[:,:1],2,axis=1),target)[0].any()
        same = errors(np.repeat(y[:,:,:1],2,axis=2),np.repeat(target[:,:,:1],2,axis=2))
        assert not same[0].any() and not same[1].any()
    outcomes = []
    for j,angle in enumerate(RINGS):
        sl = slice(j*8,j*8+8)
        t = target[...,sl]
        z = {k:y[...,sl] for k,y in fields.items()}
        prior = {k:errors(y,t) for k,y in z.items()}
        orders = []
        for g in (None,*GAINS):
            values = {}
            for k,y in z.items():
                val,counts = (rms(prior[k]),[0]*4) if g is None else stats(y,t,g,prior[k])
                values[k] = val
                print(angle,'linear' if g is None else g,k,*('%.11e'%a for a in val),*counts)
            orders.append(sign(values['both']-values['main']))
        outcomes.extend((orders[0],order) for order in orders[1:])
    assert len(outcomes)==24
    for j,name in enumerate(('drift','contrast','endpoint')):
        print(name,*[sum((u[j],v[j])==(before,after) for u,v in outcomes)
                     for before in (-1,0,1) for after in (-1,0,1)])


if __name__=='__main__':
    run(Path(__file__).with_name('patch-drift.txt').read_text())
