"""Independent phase-100 replay from checked state records."""
from importlib.util import spec_from_file_location,module_from_spec
from test_patch_slope import scalar,load_model,normalize,oracle,np,Path
from patch_drift import study,summary


def inputs():
    spec = spec_from_file_location('raw_trace',study.ROOT/'penalties'/'trace.py')
    audit = module_from_spec(spec)
    spec.loader.exec_module(audit)
    trace = audit.record()
    audit.check(trace,audit.fixture())
    states = {k:x for k,x,_,_ in trace[2]}
    ref = trace[2][0][2]
    gate,c = audit.codes(ref)
    return gate,c,{k:audit.codes(states[k])[1] for k in ('both','main','coarse')}


def response(u,c,g,key):
    assert np.array_equal(c,c.astype(int)) and c.min()>=0 and c.max()<=217
    v = (u[c.astype(int)]*g[:,None,None]).reshape(-1,3)
    r = .09+.42*np.repeat(c*g/255,16)+.16*v[:,2]
    x = .14*v[:,:2]
    if key!='float':
        k = 254 if key=='signed' else 255
        edges = .21*(np.arange(k)*2+1-k)/k
        x = .21*(2*np.searchsorted(edges,x,side='right')-k)/k
        r = np.trunc(.5+255*r)/255
    n = normalize(np.column_stack((x,np.ones(len(x)))))
    return oracle(n,r).reshape(164,-1,16,33)


def check():
    g,c,records = inputs()
    model = load_model()
    u = scalar(model,'neural',100)
    ref = response(scalar(model,'reference',100),c,g,'float')
    target = ref[:,None]
    duplicates = np.tile(target,(1,2,1,1,1))
    assert summary(duplicates,target)[0]==[0,0,0]
    y = duplicates.copy()
    y[:,1] += 1.
    y[:,:,1] = y[:,:,0]
    assert summary(y,target)[0][0]==0
    gate = np.tile(g.reshape(-1,2),(1,2)).ravel()
    rows = iter(Path(__file__).with_name('patch-drift.txt').read_text().splitlines())
    for key in ('float','signed','unsigned'):
        data = [response(u,x,gate,key) for x in records.values()]
        for start in (0,1):
            scores = []
            for arm,z in zip(records,data):
                err = (z-np.tile(ref,(1,2,1,1)))[...,start:]
                w,a,b,d = err.transpose(1,0,2,3)
                drift = (b-w)-(d-a)
                contrast = np.stack((w-a,b-d))
                rms = lambda x: np.linalg.norm(x)/np.sqrt(x.size)
                row = next(rows).split()
                assert row[:3]==[key,str(start),arm]
                np.testing.assert_allclose([rms(x) for x in (drift,contrast,err)],
                                           list(map(float,row[3:])),rtol=0,atol=3e-10)
                scores.append(np.array([rms(x) for x in drift]))
            x,y,z = scores
            assert rms(x)>rms(y)+1e-10 and rms(y)>rms(z)+1e-10
            better = sum(x+1e-10<y)
            worse = sum(y+1e-10<x)
            assert next(rows).split()==[key,str(start),'paired',str(better),str(164-better-worse),str(worse)]
            if key=='float' and not start:
                gaps = [rms(np.delete(x,i))-rms(np.delete(y,i)) for i in range(164)]
                row = next(rows).split()
                assert row[:3]==['float','0','omit'] and min(gaps)>1e-10
                np.testing.assert_allclose([min(gaps),max(gaps)],list(map(float,row[3:])),rtol=0,atol=1e-10)
    assert not list(rows)


if __name__=='__main__':
    check()
