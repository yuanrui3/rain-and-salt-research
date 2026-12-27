"""Coordinate and range controls at fixed total width."""
from itertools import product
from patch_slope import np,fields,signal,load_model,rounded,MODES


def error_rows(data):
    n,r = data[:,:3],data[:,3]
    base = signal(n,r)
    for key,w,kind in product(('xy','slope'),(1.,.21),('unsigned','signed')):
        v = n[:,:2] if key=='xy' else n[:,:2]/n[:,2:]
        assert abs(v).max()<=w
        if kind=='signed':
            u = np.floor(v*127/w+.5)*w/127
        else:
            u = (2*rounded((v/w+1)/2,8)-1)*w
        if key=='xy':
            h = 1-(u*u).sum(axis=1)
            assert h.min()>0
            a = np.column_stack([u,np.sqrt(h)])
        else:
            a = np.column_stack([u,np.ones(len(u))])
            a /= np.linalg.norm(a,axis=1,keepdims=True)
        d = abs(signal(a,rounded(r,8))-base).reshape(4,218,16,33)
        angle = np.degrees(2*np.arcsin(np.linalg.norm(a-n,axis=1)/2)).reshape(4,218,16)
        def rms(x):
            return np.mean(x*x)**.5
        values = []
        for start in (0,1):
            sub = d[:,start:]
            values.extend((angle[:,start:].max(),rms(sub),sub.max()))
        assert np.ptp(d[:,0,:,0])<1e-10
        values.extend((rms(d[:,:,:,1:]),d[0,0,0,0]))
        yield key,w,kind,*(f'{x:.8f}' for x in values)


if __name__=='__main__':
    model = load_model()
    for mode in MODES:
        for row in error_rows(fields(mode,model)):
            print(mode,*row)
