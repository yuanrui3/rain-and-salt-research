"""Scalar directional check with a separately reconstructed material."""
from pathlib import Path
from math import radians,sin,cos,pi,sqrt,hypot,floor
from test_patch_normal import scalar,load_model,np
from patch_light import signal,outputs


def unit(v):
    return tuple(x/hypot(*v) for x in v)


def point(n,r,t,p):
    c = n[0]*cos(p)+n[1]*sin(p)
    v = n[2]
    l = v*cos(t)+c*sin(t)
    h = v*cos(t/2)+c*sin(t/2)
    k = r**4
    assert min(v,l)>0
    def mask(x):
        return x+sqrt(x*x+k*(1-x*x))
    return (.04+.96*(1-cos(t/2))**5)*l*k/(pi*(1-h*h+h*h*k)**2*mask(v)*mask(l))


def material(u,b,packed):
    x,y,z = u
    n = unit((.14*x,.14*y,1.))
    r = .09+.42*b/255+.16*z
    if packed:
        n = unit([2*floor(128+127.5*c)-255 for c in n])
        r = floor(255*r+.5)/255
    return n,r


def check():
    assert abs(point((0,0,1),.5,0,0)-.16/pi)<1e-12
    assert abs(signal(np.array([[0.,0.,1.]]),np.array([.5]))[0,0]-.16/pi)<1e-12
    model = load_model()
    rows = iter(Path(__file__).with_name('patch-light.txt').read_text().splitlines())
    lamps = [(0.,0.)]+[(radians(t),radians(p)) for t in (5,15,30,60) for p in range(0,360,45)]
    for mode in ('neural','reference'):
        phases = (100,0,142,251)
        raw = [scalar(model,mode,p) for p in phases]
        for fmt,normals,rough in outputs(model,mode):
            for tag in ('both','normal','rough'):
                pairs = []
                for k,basis in enumerate(raw):
                    for i in range(16):
                        data = [material(basis[b,i],b,fmt=='packed') for b in (33,34,35)]
                        n0,r0 = data[0]
                        for j,(t,p) in enumerate(lamps):
                            ref = point(n0,r0,t,p)
                            a,x,y = [abs(point(n0 if tag=='rough' else n,r0 if tag=='normal' else r,t,p)-ref)
                                     for n,r in data]
                            assert a==0
                            pairs.append((x,y))
                a,b = np.array(pairs).T
                truth = np.array([np.mean(a*a)**.5,max(a),np.mean(b*b)**.5,max(b)])
                first,second,which,*vals = next(rows).split()
                assert (first,second,which)==(mode,fmt,tag)
                np.testing.assert_allclose(truth,list(map(float,vals[:4])),atol=5.1e-9,rtol=0)
                d = a-b
                assert list(map(int,vals[4:7]))==[(d>1e-10).sum(),(abs(d)<=1e-10).sum(),(d< -1e-10).sum()]
                if tag=='both':
                    k,i,j = map(int,vals[7:10])
                    index = (phases.index(k)*16+i)*33+j
                    assert abs(max(d)-d[index])<1e-10 and abs(max(d)-float(vals[10]))<5.1e-9
                    z = signal(normals,rough)
                    if fmt=='packed':
                        peak = (3*16+8)*33
                        assert a[peak]==max(a) and b[peak]==max(b)
                        np.testing.assert_allclose(z[:,3,8,0],[8.364949,4.36736642,4.36736642],atol=1e-8,rtol=0)
                        if mode=='reference':
                            assert set(np.flatnonzero(d>1e-10)//33)=={24}
                            np.testing.assert_allclose(z[:,1,8,16],[.00336052,.00372103,.00318219],atol=1e-8,rtol=0)
                    np.testing.assert_allclose(abs(z[1:]-z[0]).reshape(2,-1),[a,b],atol=1e-9,rtol=0)
                else:
                    assert len(vals)==7
    assert not list(rows)


if __name__=='__main__':
    check()
