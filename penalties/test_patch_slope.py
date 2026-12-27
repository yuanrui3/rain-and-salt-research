"""Independent material replay, signed storage and half-angle lighting."""
from math import cos,sin,radians
from test_patch_normal import scalar,np,load_model
from pathlib import Path

PHASES = (100,0,142,251)


def normalize(x):
    return x/np.sqrt((x*x).sum(axis=1,keepdims=True))


def oracle(n,r):
    x,y,z = n.T
    result = []
    k = r**4
    for polar in (0,5,15,30,60):
        t = radians(polar)
        for az in range(0,360,360 if t==0 else 45):
            a = radians(az)
            b = x*cos(a)+y*sin(a)
            h = b*sin(t/2)+z*cos(t/2)
            l = b*sin(t)+z*cos(t)
            assert l.min()>0
            def mask(v):
                return v+np.sqrt(v*v+k*(1-v*v))
            result.append(l*k*(.04+.96*(1-cos(t/2))**5)/
                          (np.pi*(1-h*h+k*h*h)**2*mask(z)*mask(l)))
    return np.stack(result,axis=1)


def reference(model,mode):
    u = np.stack([scalar(model,mode,p)[:218] for p in PHASES]).reshape(-1,3)
    v = .14*u[:,:2]
    assert abs(v).max()<=.21
    n = normalize(np.column_stack([v,np.ones(len(v))]))
    r = .09+.16*u[:,2]+.42*np.tile(np.repeat(np.arange(218)/255,16),4)
    return v,n,r


def encodings(v,n):
    a = 2*np.trunc(128+127.5*n)-255
    yield 'xyz',normalize(a),(0,8)
    b = a[:,:2]/255
    yield 'xy',np.column_stack((b,np.sqrt(1-(b*b).sum(axis=1)))),(0,8)
    for bits in range(6,9):
        limit = (1<<(bits-1))-1
        code = np.floor(.5+v*limit/.21).astype(int)
        raw = code%(1<<bits)
        back = np.where(raw>limit,raw-(1<<bits),raw)
        assert np.array_equal(code,back) and (back>=-limit).all()
        yield 's'+str(bits),normalize(np.column_stack([back*.21,np.full(len(n),limit)])),sorted({0,8,24-2*bits})
    yield 'float',n,(8,)


def check():
    rows = iter(Path(__file__).with_name('patch-slope.txt').read_text().splitlines())
    model = load_model()
    for mode in ('neural','reference'):
        v,n,r = reference(model,mode)
        base = oracle(n,r)
        stats = {}
        for key,a,widths in encodings(v,n):
            angle = np.degrees(np.arctan2(np.linalg.norm(np.cross(n,a),axis=1),(n*a).sum(axis=1))).max()
            for bits in widths:
                m = (1<<bits)-1
                b = np.trunc(.5+m*r)/m if bits else r
                err = abs(oracle(a,b)-base)
                values = np.array([angle,np.linalg.norm(err)/np.sqrt(err.size),err.max()])
                tag,name,size,*record = next(rows).split()
                assert (tag,name,size)==(mode,key,str(bits))
                np.testing.assert_allclose(values,list(map(float,record[:3])),rtol=0,atol=6e-9)
                p,c,i,j = map(int,record[3:])
                assert abs(err.reshape(4,218,16,33)[PHASES.index(p),c,i,j]-values[2])<1e-9
                stats[key,bits] = values[1:]
        for b in (6,7,8):
            assert (stats['s'+str(b),8]+1e-10<stats['xyz',8]).all()
        for k in [('xy',8),('s6',12),('s7',10)]:
            assert (stats['s8',8]+1e-10<stats[k]).all()
    assert not list(rows)


if __name__=='__main__':
    check()
