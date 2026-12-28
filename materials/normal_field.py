"""Check height-gradient consistency on a flat chart, with no change to the fit."""
from pathlib import Path
from hashlib import sha256
import numpy as np
import ice

HERE=Path(__file__).resolve().parent
PLAN='e0a668d098feb3c0a8ec5a9e9ab396069f961540a9df1cca22425234b83a9279'
MODEL=ice.load_model()
UV=(np.indices((4,4)).reshape(2,-1).T+.5)/4
LEVELS=(.15,.45,.7,.95)
SIDE=1/32
MODES=('reference','neural')

def slopes(uv,f,seed,mode,mask=1.):
    n=ice.evaluate(uv,f,seed,mask,MODEL,mode)[:,:3]
    assert (n[:,2]>0).all()
    return -n[:,:2]/n[:,2:]

def differential(uv,f,seed,mode):
    x=ice._features(uv,np.full(len(uv),f),seed)
    s,c=x[:,:4],x[:,4:8]
    wave=2*np.pi*ice.WAVES
    ds=c[:,:,None]*wave
    dc=-s[:,:,None]*wave
    if mode=='reference':
        w=np.array([.44,-.32,.18,.26])
        d=ice.DIRECTIONS
        assert abs(wave[:,0]*d[:,1]-wave[:,1]*d[:,0]).max()<1e-12
        vec=(s*w)@d
        dvec=np.einsum('nki,k,kj->nij',ds,w,d)
        ridge=np.tanh(3.2*(c@w)+.9*(2*f-1))
        amplitude=.65+.73*(1-ridge**2)
        factor=-2*.73*ridge*(1-ridge**2)*3.2
        da=factor[:,None]*np.einsum('nki,k->ni',dc,w)
        value=amplitude[:,None]*vec
        jac=amplitude[:,None,None]*dvec+da[:,:,None]*vec[:,None,:]
    else:
        assert mode=='neural'
        v=x
        jac=np.concatenate([ds,dc,np.zeros((len(x),1,2))],axis=1).transpose(0,2,1)
        for j in ('1','2','3'):
            v=v@MODEL['w'+j]+MODEL['b'+j]
            jac=jac@MODEL['w'+j]
            if j!='3':
                v=np.tanh(v)
                jac*=1-v[:,None,:]**2
        value=v[:,:2]
        jac=jac[:,:,:2]
    assert np.all(abs(abs(value)-1.5)>1e-8)
    jac*=abs(value[:,None,:])<1.5
    np.testing.assert_allclose(-.14*f*np.clip(value,-1.5,1.5),slopes(uv,f,seed,mode),rtol=0,atol=1e-13)
    return -.14*f*(jac[:,0,1]-jac[:,1,0])

def finite(field,uv,h):
    a,b=[(field(uv+d)-field(uv-d))/(2*h) for d in h*np.eye(2)]
    return a[:,1]-b[:,0]

def integrate(field,uv,order):
    x,w=np.polynomial.legendre.leggauss(order)
    corners=SIDE/2*np.array([[-1,-1],[1,-1],[1,1],[-1,1]])
    integral=np.zeros(len(uv))
    for a,b in zip(corners,np.roll(corners,-1,axis=0),strict=True):
        pts=uv[:,None,:]+(a+b)/2+x[None,:,None]*(b-a)/2
        vals=field(pts.reshape(-1,2)).reshape(len(uv),order,2)
        integral+=(vals@((b-a)/2))@w
    return integral

def cases():
    for seed in range(100,104):
        for f in LEVELS:
            for mode in MODES:
                yield seed,f,mode

def main():
    assert __debug__ and sha256((HERE/'NormalFieldPlan.md').read_bytes()).hexdigest()==PLAN
    print('phase frost mode curl_rms curl_max error_1e5 error_1e6 max_index max_abs_loop signed_loop first_loop')
    for seed,f,mode in cases():
        def field(uv):
            return slopes(uv,f,seed,mode)
        curl=differential(UV,f,seed,mode)
        errors=[abs(curl-finite(field,UV,h)).max() for h in (1e-5,1e-6)]
        assert errors[1]<1e-5
        lo,hi=[integrate(field,UV,n) for n in (32,64)]
        assert abs(lo-hi).max()<1e-10
        i=abs(hi).argmax()
        print(seed,f,mode,*(f'{v:.12f}' for v in (np.mean(curl**2)**.5,abs(curl).max(),*errors)),
              i,*(f'{v:.12f}' for v in (abs(hi[i]),hi[i],hi[0])))

if __name__=='__main__':
    main()
