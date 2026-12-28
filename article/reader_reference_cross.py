"""Score the original frozen forecasts against four reference integrations."""
from reader_coarse import HERE,ROOT,ice,inputs,np,sha256,redirect_stdout,StringIO
from study import obs,SURFACE,crossfit

PLAN='3e5b0b97337a93ac48fa2e56678e8f1d28034a81750a3022ce40a648be710336'
METHODS=('coarse','main','both')
PATHS=((10,10),(10,2),(2,10),(2,2))
TOL=1e-9

def build():
    with redirect_stdout(StringIO()):
        x,fold,ref,fine,q=inputs()
        q.update(crossfit(x,fold,ref))
    z,e=obs.pond.generate('train')
    keep=np.isin(e[:,3,2],np.arange(24,57,8)*60)
    z,e=z[keep],e[keep]
    assert len(z)==328 and np.array_equal(e[::2,3],e[1::2,3])
    histories={}
    for a,b in PATHS:
        states=obs.pond.rollout(z,e[:,:3],obs.solver(a))
        last=obs.solver(b)(states[:,-1],e[:,3])
        histories[a,b]=np.concatenate((states,last[:,None]),axis=1)
    targets={k:v[:,-1].reshape(164,2,2) for k,v in histories.items()}
    np.testing.assert_array_equal(targets[10,10],ref)
    np.testing.assert_array_equal(targets[10,2],fine)
    return e,histories,targets,{k:q[k] for k in METHODS}

def coverage(p):
    return SURFACE.smooth((p[...,0]/255-.04)/.90)

def contrast(q,mask,shader):
    p=SURFACE.packed(q)
    mat=SURFACE.material(p[...,2]/255,mask,shader)
    ice=SURFACE.mm(q)
    def gap(v):
        return v[:,::2]-v[:,1::2]
    return gap(ice),gap(mat[...,3]),gap(mat[...,:3])

def distances(pred,true):
    d,r,n=[x-y for x,y in zip(pred,true,strict=True)]
    return np.column_stack((np.abs(d).mean(1),np.abs(r).mean((1,2)),
                            np.linalg.norm(n,axis=-1).mean((1,2))))

def label(d):
    return (d>TOL).astype(int)-(d< -TOL).astype(int)

def interaction(values):
    return values[2,2]-values[2,10]-values[10,2]+values[10,10]

def score(targets,q):
    orig=SURFACE.packed(targets[10,10])
    gate=coverage(orig)
    frozen={k:contrast(v,np.tile(gate,(1,2)),'neural') for k,v in q.items()}
    changes={}
    errors={}
    for key,v in targets.items():
        p=SURFACE.packed(v)
        g=coverage(p)
        changes[key]=tuple(map(int,((p[...,0]!=orig[...,0]).sum(),(gate!=g).sum(),
                                    (p[...,2]!=orig[...,2]).sum())))
        target=contrast(v,g,'reference')
        errors[key]={k:distances(pred,target) for k,pred in frozen.items()}
    return changes,errors

def main():
    assert __debug__ and sha256((HERE/'ReferenceCrossPlan.md').read_bytes()).hexdigest()==PLAN
    changes,errors=score(*build()[2:])
    lines=(ROOT/'penalties/weather.txt').read_text().splitlines()
    for name in METHODS:
        row,=[s.split() for s in lines if s.startswith('errors '+name+' average ')]
        np.testing.assert_allclose(errors[10,10][name].mean(0),[float(row[i]) for i in (6,8,10)],rtol=0,atol=5.01e-12)
    delta={k:v['both']-v['main'] for k,v in errors.items()}
    def show(v):
        return ' '.join(f'{x:.12e}' for x in v)
    print('prefix final metric ice_mm rough normal')
    for k in PATHS:
        print(*k,'changed_cover_gate_frost',*changes[k])
        for name in METHODS:
            print(*k,name,show(errors[k][name].mean(0)))
        print(*k,'higher_minus_lower',show(delta[k].mean(0)))
        print(*k,'direction_changes',*(label(delta[k])!=label(delta[10,10])).sum(0))
    print('interaction',show(interaction(delta).mean(0)))

if __name__=='__main__':
    main()
