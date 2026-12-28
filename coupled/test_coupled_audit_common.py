"""Check selected assignments against an independent array layout and reject corrupt labels."""
from contextlib import redirect_stdout
from io import StringIO
from coupled_audit_common import main,certificate,MODES,HERE,np
from coupled_audit import fields,load_model,indices

assert __debug__
with redirect_stdout(StringIO()) as buf:
    main()
assert buf.getvalue()==(HERE/'coupled-audit-common.txt').read_text()
with np.load(HERE.parent/'dynamics/predictions.npz',allow_pickle=False) as raw:
    data=dict(raw)
ids=np.arange(512,640)
rows=indices(data)[ids]
model=load_model()
lines=(HERE/'coupled-audit-quota.txt').read_text().splitlines()
for key,line in zip(MODES,buf.getvalue().splitlines()[1:],strict=True):
    labels,maximum=certificate(key,lines)
    def contrast(method,mode):
        v=fields(data,labels,rows,method,mode,model)[...,3]
        return v[:,1]-v[:,0]
    target=contrast('fine','reference')
    def loss(method,mode):
        return abs(contrast(method,mode)-target).mean()
    pair=[loss('stream',mode)-loss('coarse',mode) for mode in MODES]
    name,a,b,joint=line.split()
    assert name==key and joint=='1' and min(pair)>1e-12
    np.testing.assert_allclose(pair,list(map(float,[a,b])),rtol=0,atol=1e-12)
    assert abs(float(maximum)-pair[MODES.index(key)])<=1e-12
    corrupt=lines.copy()
    pos,=[i for i,r in enumerate(corrupt) if r.startswith(key+' 10s ')]
    corrupt[pos+1]='assignment '+'0'*128
    try:
        certificate(key,corrupt)
    except AssertionError:
        pass
    else:
        raise AssertionError('unbalanced assignment')
    assert ' | '.join(f'{v:+.8f}' for v in pair) in (HERE/'CoupledAuditCommon.md').read_text()
