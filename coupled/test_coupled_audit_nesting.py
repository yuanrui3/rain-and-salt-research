"""Independently verify prices, assignment, first counterexample, and replayed gaps."""
from coupled_audit_nesting import main,HERE,F,stored,MODES,np
from io import StringIO
from contextlib import redirect_stdout
import run

assert __debug__
with redirect_stdout(StringIO()) as buf:
    main()
assert buf.getvalue()==(HERE/'coupled-audit-nesting.txt').read_text()
header,means,labels,prices,converse=map(str.split,buf.getvalue().splitlines())
assert header[0:3]==['weight','1','free'] and header[4]=='balanced'
table=stored(512)
a,b=[table[k][:,1] for k in MODES]
x=np.array([int(d) for d in labels[1]])
assert sorted(x)==sorted([0,1,2,3]*32)
def checkprice(q):
    assert len(q)==4
    total=32*sum(q)
    direct=free=F(0)
    for i,j in enumerate(x):
        r=[F(float(a[i,h]))-F(float(b[i,h])) for h in range(4)]
        floor=min(r[h]-q[h] for h in range(4))
        assert r[j]==floor+q[j]
        total+=floor
        direct+=r[j]
        free+=min(r)
    assert total==direct==128*F(header[5]) and free==128*F(header[3])
    assert free<0 and F(header[5])>F(2,10**12)
    assert means[1:3]==[f'{float(v/128):.12f}' for v in (free,total)]
q=list(map(F,prices[1:]))
checkprice(q)
try:
    checkprice([q[0]+1,*q[1:]])
except AssertionError:
    pass
else:
    raise AssertionError('bad dual accepted')

rng=np.random.Generator(np.random.PCG64(27411))
ids=np.arange(128)
for i in range(int(converse[1])+1):
    y=rng.permutation([0,1,2,3]*32)
    u,v=a[ids,y].mean(),b[ids,y].mean()
    assert min(abs(u),abs(v))>1e-12
    assert (u>0>v)==(i==int(converse[1]))
assert ''.join(map(str,y))==converse[4]
model=run.load_model()
with np.load(HERE.parent/'dynamics/predictions.npz',allow_pickle=False) as source:
    def state(key):
        return source[key][source['split']=='test',1:].reshape(128,2,2)
    for pick,text in [(x,means[3:]),(y,converse[2:4])]:
        assert sorted(pick)==sorted([0,1,2,3]*32)
        target=run.surface(state('fine'),pick,'reference',model)
        for k,t in zip(MODES,text,strict=True):
            def loss(method):
                p=run.surface(state(method),pick,k,model)
                return run.errors(p,target)[:,3]
            z=table[k][ids,1,pick]
            np.testing.assert_allclose(loss('stream')-loss('coarse'),z,atol=1e-12,rtol=0)
            assert abs(z.mean()-float(t))<=1e-12
