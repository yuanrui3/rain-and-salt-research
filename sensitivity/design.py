"""Linear and symmetric finite changes for one fixed set of light and view pairs."""
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'drying'))
import screen
import test_screen as fixture

UNITS = np.array([.1,.01,.01])
BRIGHT = np.array([.3,.5])
CUTOFF = 1e-10


def close(a,b):
    np.testing.assert_allclose(a,b,rtol=1e-8,atol=1e-8)


def inputs(name):
    mode = {'Planar':'plane','Ring':'ring'}.get(name,'full')
    rows = [f for f in fixture.fixture(mode) if f.camera == 4 and f.scan == 1]
    assert len(rows) == 1
    frame = rows[0]
    pairs = [(light,frame.view) for light in frame.lights]
    if name == 'Masked':
        pairs = pairs[:-4]
    scales = np.ones(len(pairs))
    if name == 'Noisy':
        scales[-4:] = 10.
    return pairs,scales


def residual(a,b):
    u,s,_ = np.linalg.svd(a,full_matrices=False)
    rank = int((s > CUTOFF*s[0]).sum())
    kept = u[:,:rank]
    projected = b-kept@(kept.T@b)
    direct = b - a @ np.linalg.lstsq(a,b,rcond=CUTOFF)[0]
    close(direct,projected)
    return projected, rank


def amplitude_design(pairs,shape):
    lp,x,y = shape
    n = np.array([x,y,1.])
    n /= np.linalg.norm(n)
    l,v = np.asarray(pairs).transpose(1,0,2)
    h = l+v
    h /= np.linalg.norm(h,axis=1,keepdims=True)
    cosine,q = l@n,h@n
    assert np.min(cosine)>0 and np.min(q)>0
    return np.column_stack((cosine,cosine*q**np.exp(lp)))


def finite(pairs,p,sd,direction,fraction):
    offset = UNITS*direction*fraction/2
    center = np.array([np.log(p),0.,0.])
    plus,minus = [amplitude_design(pairs,center+x) for x in (offset,-offset)]
    diff = ((plus-minus)@BRIGHT)/sd
    design = (plus+minus)/(2*sd[:,None])
    change = np.linalg.lstsq(design,-diff,rcond=CUTOFF)[0]
    low,high = BRIGHT-change/2,BRIGHT+change/2
    error = diff+design@change
    scalar = np.array([fixture.intensity(pair,[*high,*(center+offset)])-
                       fixture.intensity(pair,[*low,*(center-offset)]) for pair in pairs])/sd
    close(error,scalar)
    close((low+high)/2,BRIGHT)
    close(design.T@error,0.)
    return np.linalg.norm(error)/fraction, bool(min(*low,*high)<0)


def solve(name,p,sigma):
    pairs,scales = inputs(name)
    raw = screen.jacobian(pairs,p)
    np.testing.assert_allclose(raw,fixture.differences(pairs,p),atol=1e-7,rtol=0)
    sd = np.sqrt(2.)*sigma*scales
    a = raw[:,:2]/sd[:,None]
    b = raw[:,2:]*UNITS/sd[:,None]
    matrix = np.column_stack((a,b))
    tol = CUTOFF*np.linalg.norm(matrix,ord=2)
    projected,rank = residual(a,b)
    # Independent QR complement from original columns, never the SVD basis.
    selected = a if rank == 2 else a[:,[np.argmax(np.linalg.norm(a,axis=0))]]
    assert rank in (1,2)
    q = np.linalg.qr(selected,mode='complete')[0][:,rank:]
    close(q@(q.T@b),projected)
    _,s,vt = np.linalg.svd(projected,full_matrices=False)
    close(s,np.linalg.svd(q.T@b,compute_uv=False))
    close((a.T@projected)/np.linalg.norm(a),0.)
    fixed = np.linalg.svd(b,compute_uv=False)[-1]
    assert s[-1] <= fixed+1e-8
    # Change signal and noise to a second unit system, permute probes, and
    # change the basis of the brightness nuisance space.
    idx = np.arange(len(pairs))[::-1]
    alt = (255*raw[idx])/(255*sd[idx,None])
    rotated = alt[:,:2]@np.array([[2.,1.],[-1.,1.]])
    other,alt_rank = residual(rotated,alt[:,2:]*UNITS)
    close(other,projected[idx])
    assert alt_rank == rank
    gain = np.diag(a@BRIGHT)
    lost,gain_rank = residual(gain,b)
    assert gain_rank == len(pairs)
    close(lost,0.)
    s[s<=tol] = 0.
    if fixed<=tol:
        fixed = 0.
    k = np.count_nonzero(s)
    kind = 'unresolved' if k<3 else 'weak' if s[-1]<1 else 'strong'
    checks = []
    if k == 3 and s[1]-s[2] > 1e-8*s[0]:
        vector = vt[-1].copy()
        if vector[np.argmax(abs(vector))]<0:
            vector *= -1
        close(np.linalg.norm(projected@vector),s[-1])
        checks = [finite(pairs,p,sd,vector,f) for f in (1.,.01)]
    return (len(pairs),screen.ranks(raw)[-1],rank,k),np.array([fixed,*s]),kind,checks
