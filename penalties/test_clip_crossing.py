"""Exact segment tests, bracket and separate original six-point tie convention."""
from itertools import product
from contextlib import redirect_stdout
from io import StringIO
from clip_crossing import run,direct,segments,F,value,scan
from clip_roots import interior
from patch_drift import read,light,np


def fixtures():
    for row in product(range(6),repeat=4):
        for l,r,p in segments([(1,row)],1,5):
            for x in (l,F(l+r,2),r):
                a,b,c,d = [min(t,x) for t in row]
                assert value(p,x)==(a-b-c+d)**2
    assert scan([(1,3,(1,-4,4))],1)==([(2,2,'tangent')],[])
    assert scan([(1,2,(0,0,0)),(2,4,(0,0,0))],1)==([],[(1,4)])
    assert scan([(1,2,(0,1,-2)),(2,3,(0,2,-4))],1)==([(2,2,'break-cross')],[])
    assert scan([(1,2,(0,-1,2)),(2,3,(1,-4,4))],1)==([(2,2,'break-touch')],[])
    for p in product(range(-4,5),repeat=3):
        roots = interior(p,1,6,1)
        assert len(roots)<=2
        for u,v,kind in roots:
            assert 1<u<=v<6 and 1/u-1/v<=F(1,10**9)
            if u==v:
                assert value(p,u)==0
            else:
                assert value(p,u)*value(p,v)<0


def check():
    fixtures()
    with redirect_stdout(StringIO()) as message:
        unit,rows,parts,roots = run()
    print(message.getvalue(),end='')
    assert len(roots)==1
    u,v,kind = roots[0]
    assert kind=='cross'
    # Widen the bracket to simple decimal endpoints for the manuscript.
    g0,g1 = F(24323918047,10**9),F(24323918048,10**9)
    assert g0<unit/v<=unit/u<g1<60
    assert direct(rows,unit/g0)<0<direct(rows,unit/g1)
    assert direct(rows,F(unit,60))>0 and direct(rows,F(unit,64))>0
    # Compare each arm's RMS separately with the original tolerance.
    pred,ref = read()
    arms = [light(pred[k],'float')[...,9:17] for k in ('both','main')]
    t = light(ref,'float')[...,9:17]
    for g in (1/16,1/4,1,4,16,64):
        def norm(x):
            a = np.minimum(1/g,x)-np.minimum(1/g,t)
            return np.sqrt(np.mean((a[:,:,0]-a[:,:,1])**2))
        high,low = map(norm,arms)
        assert (high-low if g==64 else low-high)>1e-10
        exact = direct(rows,F(unit)/F(g))
        np.testing.assert_allclose(high**2-low**2,float(exact/(41984*unit**2)),atol=1e-18,rtol=1e-10)


if __name__=='__main__':
    check()
