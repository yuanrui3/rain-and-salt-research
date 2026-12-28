"""Two active assignments give a supporting upper bound independent of the search."""
from coupled_audit_free import main,F,HERE,search
from coupled_audit_switch_fixture import stored
from contextlib import redirect_stdout
from io import StringIO
from itertools import product
import run
import numpy as np

assert __debug__
with redirect_stdout(StringIO()) as buf:
    main()
assert buf.getvalue()==(HERE/'coupled-audit-free.txt').read_text()
header,decimal,lo,hi=map(str.split,buf.getvalue().splitlines())
w,value=F(header[3]),F(header[5])
assert 0<w<2 and value>(1+w)*F(1,10**12)
assert decimal==['decimal',f'{float(w):.12f}',f'{float(value):.12f}','proved','1']
cost=stored(512)
a,b=[cost[k][:,1] for k in ('reference','neural')]
models=run.load_model()
with np.load(HERE.parent/'dynamics/predictions.npz',allow_pickle=False) as src:
    states={k:src[k][src['split']=='test',1:].reshape(128,2,2) for k in ('fine','stream','coarse')}
for report,op in ((lo,min),(hi,max)):
    labels=np.array(list(map(int,report[-1])))
    assert labels.shape==(128,) and np.all(labels<4)
    sa=sn=F(0)
    for i,j in enumerate(labels):
        r=list(map(F,a[i].tolist()))
        s=list(map(F,b[i].tolist()))
        v=[x-w*y for x,y in zip(r,s,strict=True)]
        assert v[j]==min(v) and s[j]==op(y for y,z in zip(s,v,strict=True) if z==v[j])
        sa+=r[j]
        sn+=s[j]
    assert sa-w*sn==128*value
    assert (sn<0 if op==min else sn>0)
    assert report[1:3]==[f'{float(v/128):.12f}' for v in (sa,sn)]
    target=run.surface(states['fine'],labels,'reference',models)
    for mode in ('reference','neural'):
        def error(k):
            return run.errors(run.surface(states[k],labels,mode,models),target)[:,3]
        np.testing.assert_allclose(error('stream')-error('coarse'),cost[mode][np.arange(128),1,labels],atol=1e-12,rtol=0)
# As lambda moves down the minimum-N assignment caps the bound. Moving up,
# the maximum-N assignment caps it instead. Neither side can improve.
for r,s,expected in [([[2,2]],[[1,-1]],2),([[2,1]],[[1,-1]],F(3,2)),
                     ([[3,2]],[[1,1]],2),([[1,1]],[[-1,-1]],3)]:
    a,b=[[[F(x) for x in row] for row in m] for m in (r,s)]
    assert search(a,b)[2]==expected
