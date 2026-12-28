"""Numerical sensitivity stress check of two ways to evaluate the same bound."""
from fractions import Fraction as F
from reader_sphere import HERE,TIMES,np,sha256,decompose,chord,norm,histories,shade
assert __debug__ and sha256((HERE/'ReaderChordGuardPlan.md').read_bytes()).hexdigest()=='e13b7cf3d4ee1796cc2a4c143ac551e2774e0e6595eefd5c9b76d5e2680ae73e'

def alternate(a,b,c):
    return (norm(a-b)*norm(c+b)+norm(b-c)*norm(a+b))/2

b=np.array([1.,0.,0.])
peak=other=0.
for k in (F(1,2),1,2,16,256,65536,2**24,2**28):
    t=F(k)
    x=float((1-t*t)/(1+t*t))
    y=float(2*t/(1+t*t))
    a=np.array([x,y,0])
    c=np.array([x,-y,0])
    expected=float(4*t/(1+t*t))
    d=abs(chord(norm(a-b),norm(b-c))-expected)
    e=abs(alternate(a,b,c)-expected)
    print(t,d,e)
    peak=max(peak,d)
    other=max(other,e)
assert chord(2.,2.)==alternate(-b,b,-b)==0
print('peak',peak,other)
assert peak>1e-9 and other<1e-12
for t in TIMES:
    vectors=np.array([shade(q,q>0)[:,:3] for q in histories(t)[:3]])
    u,v,m,r,_=decompose(vectors)
    a,b,c=vectors/norm(vectors)[...,None]
    diff=alternate(a,b,c)-chord(u,v)
    gap=(m+r).sum()
    old=(f'{m.mean():.14f}',f'{r.mean():.14f}',f'{m.sum()/gap:.10f}' if gap else 'na')
    new=(f'{(m-diff).mean():.14f}',f'{(r+diff).mean():.14f}',f'{(m-diff).sum()/gap:.10f}' if gap else 'na')
    print(t,float(abs(diff).max()),old==new)
    assert old==new
