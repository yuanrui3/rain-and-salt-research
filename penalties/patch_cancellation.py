"""Per-storm triangle gaps in the matched weather comparison."""
from patch_drift import read,np

TIE = 1e-9


def scores(p,t):
    err = p.reshape(164,2,2,*p.shape[-2:])-t[:,None]
    a,b = err[:,:,0],err[:,:,1]
    norm = lambda x: np.linalg.norm(x,axis=-1)
    e = norm(a)+norm(b)
    c = norm(a-b)
    k = e-c
    assert k.min()>-1e-14
    return np.stack((e,k,c),axis=-1).mean(axis=(1,2))


def rows(data,t):
    for key in ('ice_order','rough_order','normal_order'):
        x,y = [scores(data[k][key],t[key]) for k in ('both','main')]
        d = x-y
        e,c = d[:,0]/2,d[:,2]
        def code(z):
            return (z>= -TIE).astype(int)+(z>TIE).astype(int)
        cells = 3*code(e)+code(c)
        counts = np.bincount(cells,minlength=9)
        def fmt(values):
            return [f'{x:.12e}' for x in values]
        yield key,'change',*fmt(d.mean(axis=0))
        yield key,'counts',*counts
        yield key,'parts',*fmt([c[cells==6].sum()/164,c[cells!=6].sum()/164])
        if key=='rough_order':
            rest = [(z.sum()-z)/163 for z in (e,c)]
            yield key,'omit',*fmt([x for z in rest for x in (z.min(),z.max())])


if __name__=='__main__':
    for row in rows(*read()):
        print(*row)
