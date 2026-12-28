"""Export order-specific roughness pairs on the active shared sites."""
from foot_boundary_bits import HERE,sha256,frames,np

PLAN='6a43aec1961e543f64c91e40de16cbdf0a15d2e6739ac1d6d50e2f5bb4e486bc'
D=2**60

def live(seed):
    (old,x,p,q),(keep,y,r,s)=frames(seed)
    assert np.array_equal(x&keep,y)
    indices=list(np.flatnonzero(y))+list(np.flatnonzero(x&~keep))
    assert len(indices)==41 and y.sum()==24
    return [(float(p[i]),float(q[i])) for i in indices]+[(float(r[i]),float(s[i])) for i in indices[:24]]

def integer(x):
    n,d=x.as_integer_ratio()
    assert D%d==0 and 0<=x<=1
    return n*(D//d)

if __name__=='__main__':
    assert __debug__ and sha256((HERE/'BoundaryFixturePlan.md').read_bytes()).hexdigest()==PLAN
    for seed in range(201):
        print(seed,*(integer(x) for row in live(seed) for x in row))
