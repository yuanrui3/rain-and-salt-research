"""Scalar fields, mix before contrasts, interpolate all segments."""
from itertools import combinations
from test_patch_drift import inputs,response,scalar,load_model,np,Path


def check():
    g,_,codes = inputs()
    u = scalar(load_model(),'neural',100)
    mask = np.tile(g.reshape(-1,2),2).ravel()
    a,b = [response(u,codes[k],mask,'float') for k in ('both','main')]
    def drift(y):
        return (y[:,2]-y[:,0])-(y[:,3]-y[:,1])
    x,y = drift(a),drift(b)
    d = (x*x-y*y).mean(axis=(0,1))
    root = Path(__file__).parent
    old = [float(r.split()[3]) for r in (root/'patch-drift.txt').read_text().splitlines()[:2]]
    assert abs(d.mean()-(old[0]**2-old[1]**2))<1e-11
    rows = iter((root/'patch-mixture.txt').read_text().splitlines())
    for i,v in enumerate(d):
        label,id_,value = next(rows).split()
        assert label=='single' and int(id_)==i
        np.testing.assert_allclose(v,float(value),rtol=1e-8,atol=1e-18)
    assert ((d>1e-12).sum(),(abs(d)<=1e-12).sum(),(d< -1e-12).sum())==(25,8,0)
    def verify(vals,indices,weights):
        def rms(z):
            mixed = np.sum(z[...,indices]*weights,axis=-1)
            return np.mean(drift(mixed)**2)**.5
        h,l = rms(a),rms(b)
        actual = [h,l,sum(d[indices]*weights),h*h-l*l]
        np.testing.assert_allclose(list(map(float,vals)),actual,rtol=1e-8,atol=1e-18)
        return actual[-1]
    for name,first,last in [('all',0,33),('ring-only',1,33),('5',1,9),('15',9,17),('30',17,25),('60',25,33)]:
        label,tag,*vals = next(rows).split()
        assert label=='group' and tag==name
        verify(vals,list(range(first,last)),np.full(last-first,1/(last-first)))
    for name,ids in [('any',range(33)),('positive',np.where(d>1e-12)[0])]:
        tag,i,j,w,*vals = next(rows).split()
        assert tag==name and int(i) in ids and int(j) in ids and int(i)<int(j)
        t = float(w)
        assert 0<=t<=1
        value = verify(vals,[int(i),int(j)],np.array([t,1-t]))
        best = min(d[list(ids)])
        for f,s in combinations(ids,2):
            mid = np.mean((x[...,f]+x[...,s])**2-(y[...,f]+y[...,s])**2)/4
            quad = 2*(d[f]+d[s]-2*mid)
            linear = d[f]-d[s]-quad
            if quad>0 and 0< -linear<2*quad:
                best = min(best,d[s]-linear**2/(4*quad))
        assert abs(best-value)<1e-18
        assert best> -1e-12
    assert next(rows)=='negative empty' and not list(rows)


if __name__=='__main__':
    check()
