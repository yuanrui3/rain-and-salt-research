"""Independent scalar checks on invented normals. No archived histories."""
import math
from itertools import product
import random

import numpy as np

import defrost_light as dl


def scalar(p,t):
    """No vectorized indexing or supplied lamp vectors."""
    order = ('Z','45+X','45+Y','45-X','45-Y','75+X','75+Y','75-X','75-Y')
    assert tuple(dl.LABELS)==order
    means = np.zeros((2,2,9))
    num = np.zeros((4,9),dtype=int)
    normal = np.zeros(2)
    n,m = p.shape[:2]
    for j,lamp in enumerate(order):
        degrees = 0 if lamp=='Z' else int(lamp[:2])
        az = 0 if j==0 else (j-1)%4
        def dot(v):
            x,y,z = v
            return z*math.cos(math.radians(degrees))+(x,y,-x,-y)[az]*math.sin(math.radians(degrees))
        for o in range(2):
            losses = [[],[]]
            euclidean = []
            for i,k in product(range(n),range(m)):
                up,ut = p[i,k,o],t[i,k,o]
                euclidean.append(math.dist(up[0]+ut[1],up[1]+ut[0])**2)
                rays = [dot(v) for v in (*up,*ut)]
                for position,z in enumerate(rays):
                    num[position//2,j] += int(z<0)
                    num[2+position//2,j] += int(abs(z)<=1e-12)
                for r,a in enumerate(([max(0.0,z) for z in rays],rays)):
                    # Squared signed sum via self- and cross-products.
                    d = [a[0],-a[1],-a[2],a[3]]
                    losses[r].append(math.fsum(x*y for x in d for y in d))
            for index,items in enumerate(losses):
                means[index,o,j] = math.fsum(items)/(n*m)
            normal[o] = math.fsum(euclidean)/(n*m)
    return (*means,normal,*num)


def check():
    rng = random.Random(791)
    def sample():
        x,y = rng.uniform(-2,2),rng.uniform(-2,2)
        z = 10**rng.uniform(-7,1)
        return np.array((x,y,z))/math.hypot(x,y,z)
    def surface(n,m):
        return np.stack([sample() for _ in range(n*m*4)]).reshape(n,m,2,2,3)
    count=0
    for n,m in [(1,1),(2,3),(7,11),(4,64)]:
        p,t = surface(n,m),surface(n,m)
        primary = scalar(p,t)
        assert np.max(abs(primary[0]-primary[1]))>1e-3
        for second in (True,False):
            actual = dl.evaluate(p,t,second)
            for k,(a,b) in enumerate(zip(actual,primary,strict=True)):
                np.testing.assert_allclose(a,b,atol=2e-14 if k<3 else 0,rtol=0)
            # Paired action reversal preserves response losses.
            dl.compare(actual,dl.evaluate(p[:,:,:,::-1],t[:,:,:,::-1],second))
            # An unpaired action reversal must be detectable on this fixture.
            assert abs(actual[0]-dl.evaluate(p,t[:,:,:,::-1],second)[0]).max()>1e-3
            # Rotate both surfaces by 90 degrees counterclockwise.
            def rotate(a):
                return np.stack([-a[...,1],a[...,0],a[...,2]],axis=-1)
            turned = dl.evaluate(rotate(p),rotate(t),second)
            perm = [0,4,1,2,3,8,5,6,7]
            dl.compare(turned,tuple(v if i==2 else v[...,perm] for i,v in enumerate(actual)))
        count+=n*m*4
    print('PASS scalar cross-products, two independent vector paths, lamp order, quarter turn and paired versus unpaired reversal',count,'matched endpoints')


if __name__=='__main__':
    check()
