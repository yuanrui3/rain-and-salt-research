"""Check sharp sphere bounds and two histories with equal reported radii."""
from math import sin,cos,dist,hypot,pi
import numpy as np
from error_circle import circle
from test_visit_example import surface
from pole_mask import write,decode
from test_normal_pair import reject
from visit_audit import replay


def histories(h,b):
    a = 7*h
    z = surface(0,0)
    orig = (z,surface(a,0),surface(a,b))
    def record(t):
        src = (*orig,surface(0,t))
        packed = write(src,'Commit')
        assert len(packed)==1068
        raw,corrected = [decode(packed,flag) for flag in (False,True)]
        np.testing.assert_allclose(replay(packed[:-112],src,'Commit'),raw,rtol=0,atol=2e-14)
        errors = np.linalg.norm(raw-np.stack(src),axis=2)
        radii = errors.astype('<f4').tobytes()
        assert len(radii)==3536
        return packed,radii,raw[-1],corrected[-1],src[-1]
    _,_,u,v,_ = record(0)
    np.testing.assert_array_equal(v,z)
    examples = []
    for t in (b/4,7*b/4):
        packed,radii,w,y,n = record(t)
        examples.append((packed,radii))
        np.testing.assert_array_equal(w,u)
        np.testing.assert_array_equal(w,y)
        before = np.linalg.norm((w-u)-(n-z))
        after = np.linalg.norm((y-v)-(n-z))
        np.testing.assert_allclose((before,after),(2*sin(t/2),2*sin(3*b/8)),rtol=0,atol=2e-15)
        delta = after**2-before**2
        assert (delta>0)==(t<b)
        lower,upper,height = circle(u[209]-z[209],w[209],2*sin(3*b/8))
        assert lower<0<upper and height>0
        assert abs(delta-(upper if t<b else lower))<2e-15
    assert examples[0]==examples[1]


def extreme(e,m,r):
    # Parameterize the circle by rotations of a point in an orthogonal
    # plane, choose angles that attain both objective extrema and min z.
    eye = np.eye(3)
    a = np.cross(m,eye[np.argmin(abs(m))])
    a /= np.linalg.norm(a)
    b = np.cross(m,a)
    s = 2*np.arcsin(r/2)
    phase = np.arctan2(e@b,e@a)
    zenith = np.arctan2(b[2],a[2])
    phi = np.r_[phase,phase+pi,zenith+pi,np.linspace(0,2*pi,41)]
    src = cos(s)*m+sin(s)*(np.outer(np.cos(phi),a)+np.outer(np.sin(phi),b))
    np.testing.assert_allclose(np.linalg.norm(src,axis=1),1.,atol=2e-15,rtol=0)
    distance = np.array([dist(n,m) for n in src])
    np.testing.assert_allclose(distance,r,atol=2e-15,rtol=0)
    delta = distance**2-np.sum(((m-src)-e)**2,axis=1)
    lo,hi,height = circle(e,m,r)
    np.testing.assert_allclose([lo,hi,height],[min(delta),max(delta),min(src[:,2])],
                               atol=1.5e-14,rtol=0)
    # Every value lies in the interval obtained from the norm alone.
    size = hypot(*e)
    assert lo>=-2*r*size-size**2-1e-14 and hi<=2*r*size-size**2+1e-14


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    for h in (1/16,1/32,1/64):
        for k in (1,2,3):
            histories(h,k*h/8)
    rng = np.random.default_rng(904)
    pole = np.array([0.,0.,1.])
    for r in (0.,1e-8,.125,1.,2.-1e-9,2.):
        for e in (pole*0,pole,-2*pole,np.array([.6,0.,-.2])):
            extreme(e,pole,r)
    for _ in range(256):
        u,m = rng.normal(size=(2,3))
        extreme(u/hypot(*u)-pole,m/hypot(*m),rng.uniform(0,2))
    acute = 0
    for _ in range(100):
        u,m = rng.normal(size=(2,3))
        m[2] = abs(m[2])
        m /= hypot(*m)
        r = rng.uniform(0,m[2])
        e = u/hypot(*u)-pole
        acute += int(e@m>0)
        extreme(e,m,r)
        lo,_,z = circle(e,m,r)
        assert z>0 and lo<=-hypot(*e)**2+1e-14
    assert 0<acute<100
    for r in (-1e-12,2.1,float('nan')):
        reject(circle,pole,pole,r)
    reject(circle,pole,pole*2,1.)
    print('PASS nine identical byte pairs, 380 circles, both extrema and the z bound')
