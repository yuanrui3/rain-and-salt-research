"""Compare a fixed coarse forecast with forecasts restarted from the reference."""
from itertools import permutations,product
from reader_reference_cross import obs,coverage,SURFACE,sha256,HERE,np,ROOT
from reader_limit import continuous

PLAN='22b7b8b3ae92ebca046b91416462612172633ce3831f08eb9ac82c3e364d88aa'
RESOLUTIONS=(10,2,0)
FACTORS=('prefix','coverage','target')
CHANNELS=('ice','rough','normal')

def forecast(prefix,last):
    branches=[]
    for early in (True,False):
        first,second=last.copy(),last.copy()
        first[:,2]=480.
        second[:,2]-=480.
        if not early:
            first,second=second,first
        half=obs.pond.advance(prefix,first,3600)
        end=obs.pond.advance(half,second,3600)
        branches.append(end.reshape(164,2,2))
    return np.stack(branches)

def data():
    e,full,targets,orig=continuous()
    initial=full[:,0]
    truth,starts,pred={}, {}, {}
    for dt in RESOLUTIONS:
        truth[dt]=targets[dt,dt]
        starts[dt]=obs.pond.rollout(initial,e[:,:3],obs.solver(dt))[:,-1]
        pred[dt]=forecast(starts[dt],e[:,3])
    assert pred[10].transpose(1,0,2,3).tobytes()==orig['coarse'].tobytes()
    return initial,e,starts,pred,truth

def contrasts(state,gate,mode):
    frost=SURFACE.packed(state)[...,2]/255.
    table=SURFACE.material(frost,np.broadcast_to(gate,frost.shape),mode)
    return (np.diff(-SURFACE.mm(state),axis=-1)[...,0],
            table[...,0,:,:]-table[...,1,:,:])

def errors(a,b):
    thick=np.abs(a[0]-b[0]).mean(1)
    v=a[1]-b[1]
    return np.stack([thick,np.abs(v[...,3]).mean((1,2)),
                     np.linalg.norm(v[...,:3],axis=-1).mean((1,2))],axis=1)

def grid(pred,truth):
    gates={dt:coverage(SURFACE.packed(q)) for dt,q in truth.items()}
    result={}
    for dt in RESOLUTIONS:
        for mode in ('reference','neural'):
            t=contrasts(truth[dt],gates[dt],mode)
            for prefix,cov in product(RESOLUTIONS,('fixed','matched')):
                mask=gates[dt if cov=='matched' else 10]
                result[dt,prefix,cov,mode]=errors(contrasts(pred[prefix],mask,'neural'),t)
    return result

def cube(scores,dt):
    return {key:scores[dt,dt if a else 10,'matched' if b else 'fixed',
                       'neural' if c else 'reference'].mean(0)
            for key in product((0,1),repeat=3) for a,b,c in [key]}

def allocate(cells):
    parts=[]
    for order in permutations(range(3)):
        position=[0,0,0]
        block=np.empty((3,3))
        for j in order:
            before=cells[tuple(position)]
            position[j]=1
            block[j]=cells[tuple(position)]-before
        parts.append(block)
    stack=np.stack(parts)
    diff=cells[1,1,1]-cells[0,0,0]
    np.testing.assert_allclose(stack.mean(0).sum(0),diff,rtol=0,atol=1e-15)
    return stack.mean(0),stack.min(0),stack.max(0)

def reconcile(scores):
    def rows(name):
        return [s.split() for s in name.read_text().splitlines()]
    inheritance=rows(ROOT/'inheritance/results.txt')
    for d in RESOLUTIONS:
        for i,ch in enumerate(CHANNELS):
            row,=[r for r in inheritance if r[:5]==['errors',str(d),'3600',ch,'FC']]
            expected=list(map(float,row[7:9]))
            np.testing.assert_allclose(scores[d,d,'matched','neural'][:,i],expected,rtol=0,atol=1e-12)
        if d==0:
            r,=[r[1:] for r in rows(HERE/'reader-limit.txt') if r[0]=='coarse']
        else:
            r,=[r[3:] for r in rows(HERE/'reader-reference-cross.txt') if r[:3]==[str(d),str(d),'coarse']]
        np.testing.assert_allclose(scores[d,10,'fixed','reference'].mean(0),list(map(float,r)),rtol=0,atol=1e-12)

def main():
    assert __debug__ and sha256((HERE/'ReferenceBridgePlan.md').read_bytes()).hexdigest()==PLAN
    scores=grid(*data()[3:])
    reconcile(scores)
    print('target_dt prefix_dt coverage target_material ice_mm rough normal')
    for key,v in scores.items():
        print(*key,*(f'{x:.12e}' for x in v.mean(0)))
    print('target_dt factor channel mean minimum maximum')
    for dt in (2,0):
        stats=allocate(cube(scores,dt))
        for i,factor in enumerate(FACTORS):
            for j,ch in enumerate(CHANNELS):
                print(dt,factor,ch,*(f'{a[i,j]:.12e}' for a in stats))

if __name__=='__main__':
    main()
