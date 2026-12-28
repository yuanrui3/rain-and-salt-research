"""Test the two quadratures and independently differentiate the archived fit."""
from contextlib import redirect_stdout
from io import StringIO
import numpy as np
import normal_field as n
import normal_field_loops as loops
import ice

def complex_curl(seed,f,mode):
    parts=[]
    for direction in np.eye(2):
        x=ice._features(n.UV+1e-20j*direction,np.full(16,f),seed)
        y=(ice._target(x) if mode=='reference' else ice._mlp(x,n.MODEL)[2])[:,:2]
        assert abs(y.real).max()<1.5
        parts.append(-.14*f*y.imag/1e-20)
    return parts[0][:,1]-parts[1][:,0]

def lines(fn,name):
    with redirect_stdout(StringIO()) as out:
        fn()
    saved=(n.HERE/name).read_text().splitlines()
    current=out.getvalue().splitlines()
    assert saved[0]==current[0] and len(saved)==len(current)==33
    for a,b in zip(saved[1:],current[1:],strict=True):
        x,y=a.split(),b.split()
        assert x[:3]==y[:3]
        yield x,y

assert __debug__
np.testing.assert_array_equal(n.UV,[(u/8,v/8) for u in (1,3,5,7) for v in (1,3,5,7)])
for field,expected in [(lambda p:p @ np.array([[2,1],[1,6]]),0),
                       (lambda p:p @ np.array([[0,.5],[-.5,0]]),1)]:
    np.testing.assert_allclose(n.finite(field,n.UV,1e-5),expected,rtol=0,atol=1e-9)
    for integral in (loops.simpson(field,n.UV),n.integrate(field,n.UV,32),n.integrate(field,n.UV,64)):
        np.testing.assert_allclose(integral,expected*n.SIDE**2,rtol=0,atol=1e-15)
for mode in n.MODES:
    for frost,mask in [(0,1),(.7,0)]:
        def blank(uv):
            return n.slopes(uv,frost,100,mode,mask)
        for values in (blank(n.UV),loops.simpson(blank,n.UV),n.integrate(blank,n.UV,64)):
            assert not np.any(values)
for seed,f,mode in n.cases():
    np.testing.assert_allclose(complex_curl(seed,f,mode),n.differential(n.UV,f,seed,mode),atol=1e-12,rtol=0)
for x,y in lines(n.main,'normal-field.txt'):
    assert len(x)==len(y)==11 and x[7]==y[7]
    for i in (3,4,5,6,8,9,10):
        assert abs(float(x[i])-float(y[i]))< (2e-9 if i in (5,6) else 2e-12)
inconclusive=[]
for x,y in lines(loops.main,'normal-field-loops.txt'):
    assert len(x)==len(y)==7 and x[3]==y[3] and x[-1]==y[-1]
    assert 0<=float(x[4])<1e-10 and abs(float(x[4])-float(y[4]))<1e-15
    assert abs(float(x[5])-float(y[5]))<1e-14
    if x[-1]!='-':
        inconclusive.append((x[:3],x[-1]))
assert inconclusive==[(['100','0.15','reference'],'7'),(['103','0.7','neural'],'5')]
