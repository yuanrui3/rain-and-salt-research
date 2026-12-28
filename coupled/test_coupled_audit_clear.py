"""Use registered target substitution after shading to check the input intervention."""
from coupled_audit_clear import main,errors,CASES,MODES,ROOT,HERE,np
from coupled_audit import indices,load_model,fields
from contextlib import redirect_stdout
from io import StringIO
from ast import literal_eval

assert __debug__
with redirect_stdout(StringIO()) as text:
    main()
assert text.getvalue()==(HERE/'coupled-audit-clear.txt').read_text()
archive=iter(text.getvalue().splitlines())
old=(HERE/'coupled-audit-switch.txt').read_text().splitlines()
melt=(HERE/'melt.txt').read_text().splitlines()
lists=[literal_eval(r.split(': ',1)[1]) for r in melt if 'IDs and first event:' in r]
with np.load(ROOT/'dynamics/predictions.npz',allow_pickle=False) as raw:
    data=dict(raw)
before={k:v.copy() for k,v in data.items()}
model=load_model()
for split,start,known in zip(('test','longer'),(512,640),lists,strict=True):
    ids=np.arange(start,start+128)
    rows=indices(data)[ids]
    clear=np.maximum(data['fine'][rows,2],data['finer'][rows,2])==0
    large=clear&(data['stream'][rows,2]>.2)
    assert [(start+i,('wet','cold')[j]) for i,j in zip(*np.where(large))]==known
    counts=[large.sum(),large.any(1).sum(),clear.sum(),clear.any(1).sum()]
    assert next(archive).split()==[split,'counts',*map(str,counts)]
    assert f'{split}: {counts[2]} of 256 branches, {counts[3]} of 128 pairs.' in melt
    assert np.all(data['coarse'][rows,2][clear]==0)
    for mode in MODES:
        def output(k):
            if mode=='scalar':
                return data[k][rows,1:,None]
            shader='reference' if k=='finer' else mode
            return fields(data,ids,rows,k,shader,model)[...,3].transpose(2,0,1,3)
        target=output('finer')
        def corrected(key,mask):
            e=output(key)-target
            e[:,:,1]=np.where(mask[:,:,None],0,e[:,:,1])
            return abs(e[:,:,1]-e[:,:,0]).mean(2)
        off=np.zeros_like(clear)
        big,empty,runs=errors(data,start,mode)
        assert np.array_equal(big,large) and np.array_equal(empty,clear)
        base=corrected('stream',off)
        coarse=corrected('coarse',off)
        parts=next(archive).split()
        values=[np.where(m,base-coarse,0).mean() for m in (large,clear&~large,~clear)]
        np.testing.assert_allclose(values,list(map(float,parts[3:])),atol=1e-12,rtol=0)
        prior,=[r for r in old if r.startswith(split+' '+mode+' 2s ')]
        assert abs(sum(values)-float(prior.split()[3]))<1e-12
        for tag,mask,(x,y) in zip(CASES,(off,large,clear,clear),runs,strict=True):
            alt=corrected('stream',mask)
            np.testing.assert_allclose((x,y),(alt,coarse),atol=1e-12,rtol=0)
            delta=alt.mean(1)-base.mean(1)
            cnt=[int((delta<-1e-12).sum()),int((abs(delta)<=1e-12).sum()),int((delta>1e-12).sum())]
            row=next(archive).split()
            assert row[:3]==[split,mode,tag] and row[4:]==list(map(str,cnt))
            assert abs(float(row[3])-alt.mean()+coarse.mean())<1e-12
assert next(archive,None) is None
assert all(np.array_equal(data[k],v) for k,v in before.items())
