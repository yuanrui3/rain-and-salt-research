"""Independent checks on constructed normals. No fitted maps."""
from math import pi, sqrt
import unittest
import numpy as np
from chord_floor import optimum

K = np.array([0.,0.,1.])
X = np.roll(K,1)
Y = np.roll(K,2)


def unit(v):
    return v/np.linalg.norm(v)


def loss(a,b,x,y):
    return (np.sum((a-x)**2,axis=-1)+np.sum((b-y)**2,axis=-1))/2


class Check(unittest.TestCase):
    def test_repair(self):
        from chord_floor import nearest
        gen = np.random.default_rng(124)
        c30 = sqrt(3)/2
        np.testing.assert_allclose(nearest(1.2*X,c30),X)
        p = .01*unit(Y+K)
        self.assertGreater(np.linalg.norm(p-nearest(p,c30)),.002)
        for scale in (1e-20,1e-80):
            projected = nearest(scale*K,c30)/scale
            np.testing.assert_allclose(projected,[c30*.5,0.,.25],rtol=1e-13)
            np.testing.assert_array_equal(nearest(scale*X,1.),0*X)
        for c in (0.,.25,.5,c30,.99,1.):
            # Build actual endpoints on a common meridian. For each tilt
            # of the lower endpoint fixed at its maximum, vary the other.
            theta = np.arccos(c)
            t = np.linspace(-theta,theta,4097)
            h = np.sin(theta)-np.sin(t)
            v = np.cos(t)-c
            def source():
                z = gen.uniform(c,1.)
                a = gen.uniform(-pi,pi)
                return sqrt(1-z*z)*(np.cos(a)*X+np.sin(a)*Y)+z*K
            for _ in range(50):
                source_d = source()-source()
                np.testing.assert_allclose(nearest(source_d,c),source_d,atol=2e-14)
            for d in [K,-K,3*X,0*Y,*gen.normal(size=(90,3))]:
                ans = nearest(d,c)
                L = np.linalg.norm(ans)
                if L:
                    highest = sqrt(max(0.,1-(L/2)**2))*np.linalg.norm(ans[:2])/L-abs(ans[2])/2
                    self.assertGreaterEqual(highest,c-1e-12)
                error = np.linalg.norm(d-ans)
                if error>1e-12:
                    candidate = np.min(np.hypot(np.linalg.norm(d[:2])-h,abs(d[2])-v))
                    self.assertLessEqual(error,candidate+1e-12)
                    self.assertLessEqual(candidate-error,theta/4096+1e-12)

    def test_plot(self):
        from pathlib import Path
        from xml.etree.ElementTree import fromstring
        from chord_figure import draw
        raw = Path(__file__).with_name('chord.svg').read_text()
        self.assertEqual(draw()+'\n',raw)
        plots = fromstring(raw).findall('.//{*}polyline')
        self.assertEqual(len(plots),2)
        for angle,plot in zip((45,15),plots):
            points = np.array([list(map(float,p.split(','))) for p in plot.get('points').split()])
            x,y = (points[:,0]-94)/590,(427-points[:,1])/460
            s = np.sin(np.deg2rad(angle))
            self.assertAlmostEqual(x[-1],s,places=6)
            self.assertEqual(x[0],0.)
            self.assertTrue(np.all(np.diff(x)>0) and np.all(np.diff(y)<=0))
            # Project the direction of the ray tangent to the tolerance ball.
            z = np.sqrt(1-s*s)*np.sqrt(1-x*x)+s*x
            np.testing.assert_allclose(y,2*(1-z),rtol=0,atol=2e-7)

    def validate(self,a,b,d,c=None):
        f,x,y = optimum(a,b,d,c)
        self.assertAlmostEqual(f,loss(a,b,x,y),places=12)
        np.testing.assert_allclose(y-x,d,atol=1e-13,rtol=0)
        for z in (x,y):
            self.assertAlmostEqual(z@z,1.,places=12)
            if c is not None:
                self.assertGreaterEqual(z[2],c-1e-13)
        return f

    def test_jump(self):
        self.assertEqual(self.validate(K,K,0*K,0),0)
        for eps in (1.,.5,.01,1e-5,1e-12,1e-40):
            r = sqrt(1-eps**2/4)
            self.assertAlmostEqual(self.validate(K,K,eps*unit(K+X),0),2-sqrt(2)*r,places=13)
            self.assertAlmostEqual(self.validate(K,K,eps*X,0),2-2*r,places=13)
            self.assertIsNone(optimum(K,K,eps*K,0))

    def test_independent_limit(self):
        from chord_floor import nearest
        for deg in (5,15,45,75):
            beta = np.deg2rad(deg)
            for rho in (.05,.1,.3,.6,.9):
                delta = min(beta,np.arcsin(rho))
                gamma = beta-delta
                target = 2-2*np.cos(gamma)
                for eps in (.1,1e-4,1e-8):
                    d = eps*(np.cos(beta)*Y+np.sin(beta)*K)
                    def ok(bound):
                        correction = nearest(d,1-bound/2)-d
                        return np.linalg.norm(correction)<=eps*rho
                    lo,hi = 0.,2.
                    self.assertTrue(ok(hi))
                    self.assertFalse(ok(lo))
                    for _ in range(48):
                        mid = (lo+hi)/2
                        if ok(mid):
                            hi = mid
                        else:
                            lo = mid
                    upper = 2-2*np.cos(gamma+np.arcsin(eps*np.cos(delta)/2))
                    self.assertLessEqual(target-1e-12,lo)
                    self.assertLessEqual(hi,upper+1e-12)
                    self.assertLessEqual(hi-target,eps+1e-12)

    def test_boundary(self):
        self.assertEqual(self.validate(X,-X,-2*X,0),0)
        self.assertEqual(self.validate(X,-X,0*K,1),2)
        self.assertAlmostEqual(self.validate(K,K,K),2)
        self.assertAlmostEqual(self.validate(X,X,0*K,.8),.8)
        self.assertAlmostEqual(self.validate(X,X,1.2*Y,.8),2)
        self.assertIsNone(optimum(X,X,1.2*Y,.801))
        self.assertIsNone(optimum(X,X,2.001*X))
        self.assertIsNone(optimum(X,X,2*X,.01))
        self.assertAlmostEqual(self.validate(K,K,1.2*X,.8),.4)
        with self.assertRaises(ValueError):
            optimum(K,K,K*np.nan)
        with self.assertRaises(ValueError):
            optimum(K,K*2,0*X)

    def test_tolerance(self):
        # Scan the full ball via scaled random offsets. Each midpoint is
        # tested through the endpoint objective, including the witness.
        rng = np.random.default_rng(360)
        for deg in (0,5,45,75):
            beta = np.deg2rad(deg)
            axis = np.cos(beta)*X+np.sin(beta)*K
            for rho in (0,.05,.1,.5,np.sin(beta),.8,1):
                delta = min(beta,np.arcsin(rho))
                gamma = beta-delta
                floor = 2-2*np.cos(gamma)
                witness = np.cos(delta)*(np.cos(gamma)*X+np.sin(gamma)*K)
                self.assertLessEqual(np.linalg.norm(witness-axis),rho+1e-14)
                for eps in (.1,1e-3,1e-8):
                    best = self.validate(K,K,eps*witness,0)
                    self.assertGreaterEqual(best,floor-1e-14)
                    self.assertLessEqual(best-floor,eps**2/2+1e-14)
                    for j in range(12):
                        shift = unit(rng.normal(size=3))*(1 if j%2 else rng.random())
                        d = eps*(axis+rho*shift)
                        self.assertGreaterEqual(self.validate(K,K,d),floor-1e-14)

    def test_angles(self):
        # Independent construction from two orthonormal columns of a random
        # frame. Sample a circle and locate cap endpoints by bisection.
        rng = np.random.default_rng(1405)
        angles = np.arange(2048)*2*pi/2048
        grid = np.array([np.sin(angles),np.cos(angles)]).T
        active = free = impossible = 0
        for i in range(120):
            a,b = [unit(np.abs(rng.normal(size=3))*[1,1,.45]) for _ in range(2)]
            basis,_ = np.linalg.qr(rng.normal(size=(3,3)))
            theta = rng.uniform(.01,1.3)
            d = 2*np.sin(theta)*basis[:,2]
            M = np.cos(theta)*basis[:,:2].T
            centre = grid@M
            lo,hi = centre-d/2,centre+d/2
            c = rng.uniform(0,.35)
            valid = np.minimum(lo[:,2],hi[:,2])>=c
            y = loss(a,b,lo,hi)
            base = self.validate(a,b,d)
            self.assertLessEqual(base,float(y.min())+1e-13)
            self.assertLessEqual(float(y.min())-base,(pi/len(grid))**2)
            if not valid.any():
                self.assertIsNone(optimum(a,b,d,c))
                impossible += 1
                continue
            best = min(y[valid])
            for j in np.where(valid!=np.roll(valid,-1))[0]:
                u,v = angles[j],angles[j]+2*pi/len(grid)
                for _ in range(48):
                    h = (u+v)/2
                    z = np.array([np.sin(h),np.cos(h)])@M
                    if (min(z[2]-d[2]/2,z[2]+d[2]/2)>=c)==valid[j]:
                        u = h
                    else:
                        v = h
                best = min(best,loss(a,b,z-d/2,z+d/2))
            ans = self.validate(a,b,d,c)
            self.assertGreaterEqual(ans,base-1e-13)
            self.assertLessEqual(ans,best+1e-13)
            self.assertLessEqual(best-ans,(pi/len(grid))**2+1e-13)
            if ans>base+1e-10:
                active += 1
                self.assertAlmostEqual(ans,best,places=12)
            else:
                free += 1
        self.assertTrue(min(active,free,impossible)>5)
        print('Constrained, free, infeasible:',active,free,impossible)


if __name__=='__main__':
    unittest.main()
