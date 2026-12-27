"""Check temporal moments against all signed loss positions."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from fractions import Fraction as F
import numpy as np
import sweep_curvature as c
import sweep_robust as m


def toys():
    matrices = c.moments()
    p = np.kron(np.eye(4),c.U.T)
    modes = (p.T @ matrices @ p).reshape(2,4,4,4,4)
    for i in range(4):
        for j in range(4):
            for k in (0,1):
                allowed = {(2,2),(3,3)}
                if k:
                    allowed |= {(0,2),(2,0)}
                if (i,j) not in allowed:
                    assert abs(modes[k,:,i,:,j]).max()<1e-13
    assert abs(modes[1,:,0,:,2]).max()>.01
    for mode in range(4):
        x = np.zeros((4,5,4,16))
        x[0,1:] = c.U[mode,:,None,None]
        a,b = c.components(x,matrices).sum(axis=(1,2))
        assert abs(b)<1e-13
        assert abs(a)<1e-13 if mode<2 else a>.1


    x = np.zeros((4,5,4,16))
    x[0,1:] = (c.U[0]+c.U[2])[:,None,None]
    assert abs(c.components(x,matrices)[1].sum()+5/91)<1e-13


def formula(data):
    x,y,z,w = (data[:,j]-data[:,0] for j in range(1,5))
    mean = (x+y+z+w)/4
    even = (x-y-z+w)/4
    odd = (-x+3*y-3*z+w)/20
    def contrast(v):
        return v[2]+v[1]-v[0]-v[3]
    def terms(v,inner):
        weight = float(F(3,13)*(F(5,6)**2+inner**2))
        total = v.sum(axis=0)**2
        squares = (v*v).sum(axis=0)
        return weight*np.mean(2*total+squares)/4,weight*np.mean(squares-total)/2
    ae,be = terms(even,F(5,14))
    ao,bo = terms(odd,F(15,14))
    cross = (-5/91)*np.mean(contrast(mean)*contrast(even))
    return ae,ao,be,bo,cross


def check(data,result):
    raw = m.model(data)[0]
    actual = result.sum(axis=(1,2))
    expect = [raw[0]-3*m.K,raw[1]]
    np.testing.assert_allclose(actual,expect,rtol=0,atol=1e-17)
    a,b = result
    terms = (a[2,2]+a[3,3],b[2,2]+b[3,3]+b[0,2]+b[2,0])
    np.testing.assert_allclose(terms,expect,rtol=0,atol=1e-17)

    np.testing.assert_allclose(formula(data),
                               [a[2,2],a[3,3],b[2,2],b[3,3],b[0,2]+b[2,0]],
                               atol=1e-20,rtol=1e-10)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    toys()
    out = StringIO()
    with redirect_stdout(out):
        c.report(check)
    print(out.getvalue(),end='')
    assert out.getvalue() in Path(__file__).with_name('SweepCurvature.md').read_text()
