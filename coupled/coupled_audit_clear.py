"""Retrospective perfect-release intervention with unchanged parked endpoints."""
from coupled_audit import HERE,ROOT,sha256,np
import run

PLAN='9b505877c2dda0b06cdb1d31c6bd49edb0915180798124339ae1c1511fb0f104'
MODES=('scalar','reference','neural')
CASES=('original','large','clear','both')

def errors(data,start,mode):
    sel=(data['group']>=start)&(data['group']<start+128)
    assert np.array_equal(data['group'][sel],np.repeat(np.arange(start,start+128),2))
    assert np.array_equal(data['wet_first'][sel],np.tile([True,False],128))
    def state(k):
        return data[k][sel,1:].reshape(128,2,2)
    clear=(state('fine')[:,:,1]==0)&(state('finer')[:,:,1]==0)
    large=clear&(state('stream')[:,:,1]>.20)
    weights=run.load_model()
    def contrast(z,shader):
        v=z[:,:,:,None] if mode=='scalar' else run.surface(z,np.arange(start,start+128),shader,weights)[...,3]
        return v[:,:,1]-v[:,:,0]
    target=contrast(state('finer'),'reference')
    def loss(key,correct):
        z=state(key).copy()
        z[:,:,1][correct]=0.
        assert np.array_equal(z[:,:,0],state(key)[:,:,0])
        assert np.array_equal(z[~correct],state(key)[~correct])
        return abs(contrast(z,mode)-target).mean(2)
    off=np.zeros_like(clear)
    a,b=loss('stream',off),loss('coarse',off)
    c=loss('stream',clear)
    return large,clear,[(a,b),(loss('stream',large),b),(c,b),(c,loss('coarse',clear))]

def main():
    assert __debug__ and sha256((HERE/'CoupledAuditClearPlan.md').read_bytes()).hexdigest()==PLAN
    with np.load(ROOT/'dynamics/predictions.npz',allow_pickle=False) as raw:
        data=dict(raw)
    for split,start in [('test',512),('longer',640)]:
        for mode in MODES:
            large,clear,results=errors(data,start,mode)
            if mode=='scalar':
                print(split,'counts',*(int(x.sum()) for x in [large,large.any(1),clear,clear.any(1)]))
            a,b=results[0]
            print(split,mode,'parts',*(f'{(a-b)[sel].sum()/a.size:.12f}' for sel in (large,clear&~large,~clear)))
            for tag,(x,y) in zip(CASES,results,strict=True):
                delta=(x-a).mean(1)
                print(split,mode,tag,f'{(x-y).mean():.12f}',*(int(f.sum()) for f in
                      (delta< -1e-12,abs(delta)<=1e-12,delta>1e-12)))

if __name__=='__main__':
    main()
