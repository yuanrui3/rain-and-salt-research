"""Hand derivatives and a second arithmetic path for a selected shader."""
from patch_light import np,directions,signal


def values(x):
    n = np.column_stack([x[:,:2],np.ones(len(x))])
    n /= np.linalg.norm(n,axis=1,keepdims=True)
    return n,x[:,2]


def ordinary(x):
    return signal(*values(x))


def reference(x,grad=False):
    n,r = values(x)
    l = directions()
    h = l+[0.,0.,1.]
    h /= np.linalg.norm(h,axis=1,keepdims=True)
    u = n @ h.T
    a = n @ l.T
    b = n[:,2:3]
    k = r[:,None]**4
    cross = np.cross(n[:,None,:],h)
    den = (cross**2).sum(axis=-1)+k*u**2
    def root(t):
        return np.sqrt(k+(1-k)*t*t)
    def smith(t):
        return 2*t/(t+root(t))
    f = .04+.96*(1-h[:,2])**5
    y = k*f*smith(a)*smith(b)/(4*np.pi*b*den**2)
    if not grad:
        return y
    out = []
    for j in range(3):
        dn = (np.eye(3)[j]-n*n[:,j:j+1])*b if j<2 else np.zeros_like(n)
        dk = 4*r[:,None]**3 if j==2 else 0.
        da,db,du = dn @ l.T,dn[:,2:3],dn @ h.T
        def log_smith(t,dt):
            dz = ((1-t*t)*dk+2*(1-k)*t*dt)/(2*root(t))
            return dt/t-(dt+dz)/(t+root(t))
        dden = dk*u*u+2*(k-1)*u*du
        out.append(y*(dk/k-2*dden/den+log_smith(a,da)+log_smith(b,db)-db/b))
    return np.stack(out,axis=-1)


def centered(fn,x):
    def diff(h):
        return np.stack([(fn(x+e*h)-fn(x-e*h))/(2*h) for e in np.eye(3)],axis=-1)
    return (4*diff(5e-6)-diff(1e-5))/3


def compare(x,jac):
    for name,other in [('original',centered(ordinary,x)),('stable',centered(reference,x)),
                       ('hand',reference(x,True))]:
        errors = np.abs(other-jac)
        bad = np.argwhere(~np.isclose(other,jac,atol=1e-7,rtol=1e-7))
        yield name,errors,bad
