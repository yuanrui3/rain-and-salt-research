"""Recompute with one actual reference tensor per witness and both shaders."""
from contextlib import redirect_stdout
from io import StringIO
from coupled_audit_joint import HERE,main,witness,MODES
import run
import numpy as np

assert __debug__
with redirect_stdout(StringIO()) as buf:
    main()
assert buf.getvalue()==(HERE/'coupled-audit-joint.txt').read_text()
records=buf.getvalue().splitlines()[1:]
weights=run.load_model()
with np.load(HERE.parent/'dynamics/predictions.npz',allow_pickle=False) as raw:
    data=dict(raw)
def state(key):
    return data[key][data['split']=='test',1:].reshape(128,2,2)
for (source,n),line in zip([('reference',22),('neural',24)],records,strict=True):
    labels,picks=witness(source)
    assert len(picks)==n and line.split()[:2]==[source,str(n)]
    ids=np.asarray(labels)
    z=state('finer').copy()
    z[sorted(picks)]=state('fine')[sorted(picks)]
    truth=run.surface(z,ids,'reference',weights)
    def loss(key,mode):
        y=run.surface(state(key),ids,mode,weights)
        return run.errors(y,truth)[:,3].mean()
    pair=[loss('stream',k)-loss('coarse',k) for k in MODES]
    np.testing.assert_allclose(pair,list(map(float,line.split()[2:])),atol=1e-12,rtol=0)
    assert pair[0]>0 and (pair[1]>0)==(n==24)
upper,=[r for r in (HERE/'coupled-audit-quota.txt').read_text().splitlines() if r.startswith('neural upper ')]
assert upper.split()[2]=='23' and float(upper.split()[3])<0
