"""Fixed-feature physics-informed networks for a two-store catchment."""
from pathlib import Path
from hashlib import sha256
import numpy as np

T = 24.
START = np.array([12.,65.,0.])
M = np.array([[-1/48,0,0],[1/48,-1/840,0],[0,1/840,0]])
TRAIN = [(0,0,0,0),(1,0,0,0),(0,1,0,0),(0,0,1,0)]
TEST = [(.15,.45,.85,0),(.85,.45,.15,0),(.2,.9,.2,0),(.8,.1,.8,0),
        (.3,.3,.3,0),(1,1,1,0),(.5,.5,.5,2),(.5,.5,.5,-2)]
HOURS = np.arange(1.,25.)
SENSORS = np.array([0.,.5,1.])


def rain(theta,z):
    a,b,c,d = theta
    return a*(1-z)**2+2*b*z*(1-z)+c*z*z+d*z*(1-z)*(2*z-1)


def trunk(z):
    h = np.tanh(3*(z[:,None]-np.arange(8)/7))
    v = np.column_stack((np.ones(len(z)),h))
    dz = np.column_stack((np.zeros(len(z)),3*(1-h*h)))
    return z[:,None]*v,(v+z[:,None]*dz)/T


def features(z,theta,operator):
    branch = np.r_[1.,rain(theta,SENSORS)] if operator else np.ones(1)
    return tuple((v[:,:,None]*branch).reshape(len(z),-1) for v in trunk(z))


def fit(cases,operator):
    z = (np.arange(32)+.5)/32
    design,targets = [],[]
    for theta in cases:
        v,dv = features(z,theta,operator)
        # Each column is a feature paired with one state component.
        block = dv[:,None,:,None]*np.eye(3)[None,:,None,:]-v[:,None,:,None]*M[None,:,None,:]
        target = np.tile(M@START,(len(z),1))
        target[:,0] += rain(theta,z)
        design.append(block.reshape(len(z)*3,-1))
        targets.append(target.ravel())
    A,b = np.vstack(design),np.concatenate(targets)
    w,_,rank,_ = np.linalg.lstsq(A,b,rcond=1e-12)
    assert rank==len(w)==(108 if operator else 27)
    return w.reshape(-1,3)


def predict(w,theta,operator):
    v,_ = features(np.r_[0.,HOURS/T],theta,operator)
    y = START+v@w
    assert np.array_equal(y[0],START)
    return y[1:]


def euler(theta):
    y = START.copy()
    rows = []
    for t in HOURS:
        y = y+M@y
        y[0] += rain(theta,(t-.5)/T)
        rows.append(y.copy())
    return np.array(rows)


def reference(theta):
    # Integrate the Green functions directly with high-order Gauss quadrature.
    nodes,weights = np.polynomial.legendre.leggauss(24)
    s = HOURS[:,None]*(1+nodes)/2
    amounts = weights*HOURS[:,None]/2*rain(theta,s/T)
    def pool(k):
        return START[0]*np.exp(-k*HOURS)+(amounts*np.exp(-k*(HOURS[:,None]-s))).sum(axis=1)
    a,b = 1/48,1/840
    x = pool(a)
    g = START[1]*np.exp(-b*HOURS)+a/(a-b)*(pool(b)-x)
    water = pool(0)+START[1]
    return np.column_stack((x,g,water-x-g)),water


def series(theta):
    # Independent coefficient recursion in z, including a differential equation for Q.
    a,b,c,d = theta
    forcing = [a,2*b-2*a-d,a-2*b+c+3*d,-2*d]+[0.]*36
    coeff = [[12.,65.,0.]]
    for n,u in enumerate(forcing,1):
        x,g,_ = coeff[-1]
        coeff.append([(24*u-x/2)/n,(x/2-g/35)/n,g/(35*n)])
    return np.polynomial.polynomial.polyval(HOURS/24,np.array(coeff)).T


def reconstruct(theta):
    l,m,r = rain(theta,SENSORS)
    return l,2*m-(l+r)/2,r,0


def evaluate():
    assert sha256(Path(__file__).with_name('Plan.md').read_bytes()).hexdigest()==(
        '7bc94f1ba9286042b1c4430a2592793ef8e6fb4444788ee5770fc370b039d816')
    z = np.arange(1,20)/20
    for op in (False,True):
        def phi(t):
            return features(t,TEST[0],op)
        diff = (phi(z+1e-6)[0]-phi(z-1e-6)[0])/(2e-6*T)
        assert np.max(abs(diff-phi(z)[1]))<1e-9
    weights = fit(TRAIN,True)
    records = []
    for theta in TEST:
        truth,water = reference(theta)
        assert np.max(abs(truth-series(theta)))<1e-9
        data = {'persistence':np.tile(START,(24,1)),'Euler':euler(theta),
                'PINN':predict(fit([theta],False),theta,False),
                'operator':predict(weights,theta,True),
                'sensor-exact':reference(reconstruct(theta))[0]}
        assert all(np.isfinite(y).all() for y in data.values())
        records.append((truth,water,data))
    a,b = records[-2:]
    assert np.array_equal(rain(TEST[-2],SENSORS),rain(TEST[-1],SENSORS))
    assert abs(a[1][-1]-b[1][-1])<1e-10
    assert np.array_equal(a[2]['operator'],b[2]['operator'])
    print('Terminal worst-case lower bounds (mm)',*(f'{x:.9g}' for x in abs(a[0][-1]-b[0][-1])/2))
    for name,rows in [('ordinary',records[:6]),('aliased',records[6:])]:
        truth = np.vstack([r[0] for r in rows])
        water = np.concatenate([r[1] for r in rows])
        errors = {}
        print(name,'method soil_MAE groundwater_MAE release_MAE peak_mass_defect invalid_hours')
        for method in rows[0][2]:
            pred = np.vstack([r[2][method] for r in rows])
            mae = abs(pred-truth).mean(axis=0)
            defect = abs(pred.sum(axis=1)-water).max()
            bad = int(((pred[:,0]>135-75.6)|(pred[:,0]<0)|(pred[:,1]<0)|(pred[:,2]<0)).sum())
            errors[method] = mae
            print(method,*(f'{x:.9g}' for x in [*mae,defect]),bad)
            if method=='operator' and name=='ordinary':
                passed = bool(np.all(mae<errors['Euler']) and defect<=.01 and bad==0)
                print('ordinary screen',passed)
    print('PASS reference, derivative, initial state and sensor controls')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    evaluate()
