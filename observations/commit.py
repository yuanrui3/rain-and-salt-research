"""Retain learned or physical proposals on one fixed grid of eight updates."""
from pathlib import Path
from hashlib import sha256
from study import pond,solver,surface,block,np

PLAN='3e99b6972029099e85de905c897c43be1256747586bb8abd34328691cd570e81'
HERE=Path(__file__).resolve().parent
CHANNELS=('ice10','ice2','rough','normal')
BAND=1e-9

def fixture():
    initial,events=pond.generate('train')
    keep=np.isin(events[:,3,2],[3840,7680])
    assert keep.sum()==112 and np.array_equal(keep[::2],keep[1::2])
    z=pond.rollout(initial[keep],events[keep,:3],solver(10))[:,-1]
    common=events[keep,3]
    return z,common,pond.fit(initial,events),solver(10)(z,common),solver(2)(z,common)

def advance_batch(z,e,masks,learned):
    assert z.shape==(112,2) and e.shape==(112,11)
    assert np.array_equal(e[::2],e[1::2]) and np.isin(e[:,2],[3840,7680]).all()
    assert masks.ndim==2 and masks.shape[1]==len(z) and masks.dtype.kind in 'iu'
    assert ((masks>=0)&(masks<256)).all() and (masks==masks[:,:1]).all()
    step=block(e,e[:,2]/8)
    assert np.isin(step[:,2],[480,960]).all() and np.array_equal(8*step[:,2],e[:,2])
    q=np.tile(z,(len(masks),1))
    event=np.tile(step,(len(masks),1))
    for bit in range(8):
        a=solver(3600)(q,event)
        b=learned(q,event)
        q=np.where(((masks.ravel()>>bit)&1)[:,None],b,a)
    return q.reshape(len(masks),len(z),2)

def evaluate(z,e,learned,ten,two):
    gate=surface.smooth((surface.packed(ten)[:,0]/255.-.04)/.90)
    def render(q,mode):
        return surface.material(surface.packed(q)[...,2]/255.,np.broadcast_to(gate,q.shape[:-1]),mode)
    ref=render(ten,'reference')
    results=[]
    for ids in np.arange(256).reshape(-1,8):
        q=advance_batch(z,e,np.repeat(ids[:,None],len(z),axis=1),learned)
        def delta(v):
            return v[:,::2]-v[:,1::2]
        def ice(t):
            return abs(delta(surface.mm(q)-surface.mm(t)))
        error=delta(render(q,'neural')-ref)
        normal=np.sqrt(np.sum(error[...,:3]**2,axis=-1)).mean(2)
        results.append(np.stack([ice(ten),ice(two),abs(error[...,3]).mean(2),normal],axis=-1))
    return np.concatenate(results)

def report(scores,e):
    print('minutes n metric physical final earlier all earlier_off earlier_on interaction lower tie higher last_lower last_tie last_higher last_min last_max')
    for d in (64,128,0):
        keep=(e[::2,2]==d*60) if d else np.ones(56,bool)
        for j,label in enumerate(CHANNELS):
            m=scores[:,keep,j]
            mu=m.mean(1)
            p,f,h,a=mu[[0,128,127,255]]
            early0,early1=h-p,a-f
            def counts(x):
                return [int(b.sum()) for b in (x< -BAND,abs(x)<=BAND,x>BAND)]
            last=mu[128:]-mu[:128]
            fmt=lambda v:f'{v:.12f}'
            print(d or 'pooled',int(keep.sum()),label,*map(fmt,[p,f,h,a,early0,early1,early1-early0]),
                  *counts(m[255]-m[128]),*counts(last),fmt(last.min()),fmt(last.max()))

if __name__=='__main__':
    assert __debug__ and sha256((HERE/'CommitPlan.md').read_bytes()).hexdigest()==PLAN
    args=fixture()
    report(evaluate(*args),args[1])
