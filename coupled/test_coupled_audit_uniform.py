"""Exact sums on each permutation, alternative covariance, replay first marginal hits."""
from contextlib import redirect_stdout
from io import StringIO
from coupled_audit_uniform import HERE,stored,main,np
import run

assert __debug__
with redirect_stdout(StringIO()) as buf:
    main()
assert buf.getvalue()==(HERE/'coupled-audit-uniform.txt').read_text()
lines=iter(buf.getvalue().splitlines())
data=stored(512)
def cov(a,b):
    x=a-a.mean(1,keepdims=True)
    y=b-b.mean(1,keepdims=True)
    gram=x@y.T/4
    return (gram.trace()-(gram.sum()-gram.trace())/127)/128**2
def exact(z):
    pairs=[float(x).as_integer_ratio() for x in z.flat]
    unit=max(y for x,y in pairs)
    return [[x*(unit//y) for x,y in pairs[i:i+4]] for i in range(0,len(pairs),4)]
with np.load(HERE.parent/'dynamics/predictions.npz',allow_pickle=False) as f:
    def state(k):
        return f[k][f['split']=='test',1:].reshape(128,2,2)
    weights=run.load_model()
    for t,key in enumerate(('2s','10s')):
        a,b=[data[m][:,t] for m in ('reference','neural')]
        sx,sy=[np.sqrt(cov(z,z)) for z in (a,b)]
        rec=next(lines).split()
        assert rec[:2]==[key,'moments']
        np.testing.assert_allclose(list(map(float,rec[2:])),[a.mean(),b.mean(),sx,sy,cov(a,b)/(sx*sy)],atol=1e-12,rtol=0)
        rng=np.random.Generator(np.random.PCG64(27411))
        rows=[exact(a),exact(b)]
        counts=[0]*5
        for _ in range(32768):
            p=rng.permutation([0,1,2,3]*32)
            ids=p.tolist()
            x,y=[sum(r[j] for r,j in zip(cost,ids,strict=True)) for cost in rows]
            flags=[x>0,y>0,x>0 and y>0,x>0 or y>0,x==0 or y==0]
            for i,flag in enumerate(flags):
                if flag and not counts[i] and i in (0,1,2):
                    truth=run.surface(state(('finer','fine')[t]),p,'reference',weights)
                    for mode,val in zip(('reference','neural'),(x,y),strict=True):
                        def err(k):
                            return run.errors(run.surface(state(k),p,mode,weights),truth)[:,3].mean()
                        assert (err('stream')>err('coarse'))==(val>0)
                counts[i]+=flag
        assert next(lines).split()==[key,'counts','32768',*map(str,counts)]
        assert counts[2]==0
assert next(lines,None) is None
