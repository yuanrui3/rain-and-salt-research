"""Diagnostic on artificial directions only, with closed-form scalar comparison."""
from pathlib import Path
from hashlib import sha256
import sys
from math import radians,cos,sin,log,sqrt
from collections import Counter
import numpy as np
here=Path(__file__).resolve().parent
assert __debug__
src=here
assert sha256((src/'screen.py').read_bytes()).hexdigest()=='21dca8bd49b59677d71e217226bc3bba896f05c7a69ae05143f374f5c3281950'
sys.path.insert(0,str(src))
from screen import jacobian,ranks
def make(angles,p):
    rays=[]
    rows=[]
    for zenith in angles:
        z=radians(zenith)
        c=cos(z)
        t=cos(z/2)**p
        k=sin(z)*(.3+.5*t)+.5*c*p*t*sin(z/2)/cos(z/2)
        assert k>0 and 0<t<1 and c>0
        for az in range(0,360,30*len(angles)):
            x,y=cos(radians(az)),sin(radians(az))
            rays.append(((sin(z)*x,sin(z)*y,c),(0.,0.,1.)))
            rows.append((c,c*t,c*t*log(t)/2,k*x,k*y))
    j=jacobian(rays,p)
    assert j.shape==(12,5)
    np.testing.assert_allclose(j,rows,rtol=3e-13,atol=1e-14)
    np.testing.assert_allclose(j[:,:3].T@j[:,3:],0,atol=1e-13)
    return j
def report(angles,p):
    j=make(angles,p)
    sig=np.linalg.svd(j,compute_uv=False)
    u=j[:,2]
    assert sig[0]>0 and np.linalg.norm(u)>0
    residual=u-j[:,:2]@np.linalg.lstsq(j[:,:2],u,rcond=None)[0]
    relative=np.linalg.norm(residual)/np.linalg.norm(u)
    rank=ranks(j)
    n=len(angles)
    exact=(min(n,2),n,n+2)
    if n<3:assert relative<1e-11 and rank==exact
    else:assert relative>0
    print(p,tuple(angles),''.join(map(str,rank)),f'{sig[-1]/sig[0]:.9g}',f'{relative:.9g}')
    return (n,rank)
groups=Counter()
for p in (4,16,64):
    groups[report([37],p)]+=1
    for d in (.01,.1,1,10):
        for zs in ([37-d,37+d],[37-d,37,37+d]):
            groups[report(zs,p)]+=1
print(groups)
