"""Reconstruct reference inputs and directly difference paired responses."""
from test_patch_slope import scalar,load_model,np,Path,normalize,oracle,PHASES
from test_patch_storm import audit_source


def material(u,c,g):
    v = (g[:,None,None,None]*u[:,c].transpose(1,0,2,3)).reshape(-1,3)
    f = np.repeat(c/255,64)*np.repeat(g,64)
    return v[:,:2]*.14,.09+.42*f+.16*v[:,2]


def check():
    model = load_model()
    rows = iter(Path(__file__).with_name('patch-effects.txt').read_text().splitlines())
    g,c = audit_source()
    assert len(g)==328
    winners = []
    for mode in ('neural','reference'):
        u = np.array([scalar(model,mode,p) for p in PHASES])
        for tag,gate in [('actual',g),('unit',np.ones_like(g))]:
            v,r = material(u,c,gate)
            def read(x,y):
                n = normalize(np.column_stack([x,np.ones(len(y))]))
                return oracle(n,y).reshape(164,2,4,16,33)
            exact = read(v,r)
            approx = []
            for m in (254,255):
                boundaries = .21*(np.arange(m)*2+1-m)/m
                grid = .21*(2*np.searchsorted(boundaries,v,side='right')-m)/m
                approx.append(read(grid,np.trunc(255*r+.5)/255))
            for start in (0,1):
                pairs,results = [],[]
                for label,y in zip(('signed','unsigned'),approx):
                    a,b = y[...,start:],exact[...,start:]
                    e = a-b
                    delta = (a[:,0]-a[:,1])-(b[:,0]-b[:,1])
                    per = np.linalg.norm(delta.reshape(164,-1),axis=1)/np.sqrt(delta[0].size)
                    pairs.append(per)
                    dot = np.vdot(e[:,0],e[:,1])/delta.size
                    metrics = [np.linalg.norm(e)/np.sqrt(e.size),abs(e).max(),
                               np.linalg.norm(per)/np.sqrt(164),abs(delta).max(),dot]
                    results.append(metrics)
                    row = next(rows).split()
                    assert row[:4]==[mode,tag,str(start),label]
                    np.testing.assert_allclose(metrics,list(map(float,row[4:])),atol=1e-9,rtol=0)
                    assert abs(metrics[2]**2-2*(metrics[0]**2-dot))<1e-12
                wins = sum(a+1e-10<b for a,b in zip(*pairs))
                losses = sum(b+1e-10<a for a,b in zip(*pairs))
                assert next(rows).split()==[mode,tag,str(start),'counts',str(wins),str(164-wins-losses),str(losses)]
                x,y = results
                assert x[0]+1e-10<y[0]
                if x[2]>y[2]+1e-10:
                    winners.append((mode,tag,start))
                else:
                    assert x[2]+1e-10<y[2]
    assert not list(rows)
    assert winners==[('reference','actual',1),('reference','unit',1)]


if __name__=='__main__':
    check()
