"""Use original error-first scoring on an interleaved surface axis."""
from contextlib import redirect_stdout
from io import StringIO
from coupled_audit_transfer import HERE,ROOT,np,measures,main
import run

assert __debug__
with redirect_stdout(StringIO()) as output:
    main()
assert output.getvalue()==(HERE/'coupled-audit-transfer.txt').read_text()
with np.load(ROOT/'dynamics/predictions.npz',allow_pickle=False) as raw:
    data=dict(raw)
weights=run.load_model()
report=iter(output.getvalue().splitlines()[1:])
prior=(HERE/'coupled-audit-surface.txt').read_text().splitlines()
for split,start in [('test',512),('longer',640)]:
    sel=data['split']==split
    assert np.array_equal(data['group'][sel],np.repeat(np.arange(start,start+128),2))
    def render(key,mode):
        z=data[key][sel][:,1:].reshape(128,2,2)
        return run.surface(z.repeat(4,axis=0),np.arange(512)%4,mode,weights)
    target=render('finer','reference')
    def error(f,g):
        return run.errors(f,g)[:,3].reshape(128,4)
    def both(key):
        a=render(key,'reference')
        b=render(key,'neural')
        return error(a,target),error(b,target),error(a,b)
    p,q,r=both('stream')
    u,v,w=both('coarse')
    d,n,b=p-u,q-v,r+w
    np.testing.assert_allclose((d,n,b),measures(data,start),atol=1e-12,rtol=0)
    assert min(abs(d).min(),abs(n).min())>1e-12
    for key,x in [('D',d),('N',n),('B',b),('D-B',d-b),('D+B',d+b)]:
        row=next(report).split()
        assert row[:2]==[split,key]
        values=[sum(f(r) for r in x)/128 for f in [min,max]]
        values.insert(0,sum(r[i%4] for i,r in enumerate(x))/128)
        np.testing.assert_allclose(values,list(map(float,row[2:])),atol=1e-12,rtol=0)
        if key=='N':
            other,=[line.split() for line in prior if line.startswith(split+' state action ')]
            assert row[2:]==[other[i] for i in (3,7,8)]
    count=np.count_nonzero(np.sign(d)!=np.sign(n))
    assert next(report)==f'{split} flips {count} ties 0'
assert next(report,None) is None
