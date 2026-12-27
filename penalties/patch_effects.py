"""Errors in a stored lighting response and in its paired weather contrast."""
from patch_light import signal,MODES,load_model,UV,evaluate,np,PHASES
from patch_storm import source
from patch_slope import rounded


def responses(model,mode,gate,codes):
    x = np.stack([evaluate(np.tile(UV,(len(codes),1)),np.repeat(codes/255,16),
                          p,np.repeat(gate,16),model,mode) for p in PHASES])
    x = x.transpose(1,0,2).reshape(-1,4)
    n,r = x[:,:3],x[:,3]
    y = signal(n,r)
    v = n[:,:2]/n[:,2:]
    assert abs(v).max()<=.21
    for key,u in [('signed',np.floor(v*127/.21+.5)*.21/127),
                  ('unsigned',.21*(2*rounded((v/.21+1)/2,8)-1))]:
        a = np.column_stack([u,np.ones(len(u))])
        a /= np.linalg.norm(a,axis=1,keepdims=True)
        yield key,(signal(a,rounded(r,8))-y).reshape(164,2,16,4,33)


def stats(errors,start):
    paired = []
    for label,x in errors:
        e = x[...,start:]
        diff = e[:,0]-e[:,1]
        pair = (diff**2).mean(axis=(1,2,3))**.5
        paired.append(pair)
        product = (e[:,0]*e[:,1]).mean()
        assert abs((diff**2).mean()-2*((e**2).mean()-product))<1e-10
        yield label,*(f'{v:.10f}' for v in ((e**2).mean()**.5,abs(e).max(),
                                            (diff**2).mean()**.5,abs(diff).max(),product))
    gap = paired[0]-paired[1]
    yield 'counts',(gap< -1e-10).sum(),(abs(gap)<=1e-10).sum(),(gap>1e-10).sum()


if __name__=='__main__':
    model = load_model()
    _,g,c = source()
    for mode in MODES:
        for tag,gate in [('actual',g),('unit',np.ones_like(g))]:
            errors = list(responses(model,mode,gate,c))
            for start in (0,1):
                for row in stats(errors,start):
                    print(mode,tag,start,*row)
