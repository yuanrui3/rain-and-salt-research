"""Local roughness signal on the four synthetic acquisition lights."""
from decimal import Decimal as D, localcontext
from pathlib import Path
from math import sqrt
import runpy
import numpy as np


def jacobian(x,y,r):
    lights = np.array([[.6,0,.8],[-.6,0,.8],[0,.6,.8],[0,-.6,.8],[0,0,1]])
    half = lights+[0.,0.,1.]
    half /= np.linalg.norm(half,axis=1)[:,None]
    z = sqrt(1-x*x-y*y)
    n = np.array([x,y,z])
    dn = np.array([[1,0],[0,1],[-x/z,-y/z]])
    l,h = lights@n,half@n
    assert min(l)>0 and min(h)>0
    p = 2/r**2-2
    spec = .5*h**p
    f = l*(.3+spec)
    tilt = (.3+spec)[:,None]*(lights@dn)+(l*spec*p/h)[:,None]*(half@dn)
    rough = -4/r**3*l*spec*np.log(h)
    return np.column_stack([tilt,rough,f])


def scalar(x,y,r,g):
    z = (1-x*x-y*y).sqrt()
    result = []
    for a in (x,-x,y,-y,None):
        beam = z if a is None else (3*a+4*z)/5
        cos = z if a is None else (a+3*z)/D(10).sqrt()
        lobe = ((2*(1-r*r)/(r*r))*cos.ln()).exp()
        result.append(g.exp()*beam*(3+5*lobe)/10)
    return result


def finite(x,y,r):
    step = D('1e-23')
    cols = []
    for i in range(4):
        left = [x,y,r,D(0)]
        right = left.copy()
        left[i] -= step
        right[i] += step
        cols.append([(b-a)/(2*step) for a,b in zip(scalar(*left),scalar(*right))])
    return cols


def gram(cols,ids,m):
    def dot(a,b):
        return sum(x*y for x,y in zip(a[:m],b[:m]))
    rows = [[dot(cols[i],cols[j]) for j in (*ids,2)] for i in ids]
    for i,row in enumerate(rows):
        diag = row[i]
        assert diag>D('1e-30')
        row[:] = [x/diag for x in row]
        for j,other in enumerate(rows):
            if i!=j:
                other[:] = [x-other[i]*y for x,y in zip(other,row)]
    errors = [cols[2][k]-sum(row[-1]*cols[j][k] for row,j in zip(rows,ids))
              for k in range(m)]
    return dot(errors,errors).sqrt()


def probe(shader,x,y,r):
    j = jacobian(float(x),float(y),float(r))
    raw = np.array([[float(x),float(y),sqrt(1-float(x)**2-float(y)**2),float(r)]])
    np.testing.assert_allclose(j[:4,3],shader(raw)[0],atol=1e-12,rtol=1e-12)
    cols = finite(x,y,r)
    np.testing.assert_allclose(j,np.array(cols,dtype=float).T,atol=1e-10,rtol=1e-10)
    out = []
    for m,ids in [(4,(0,1)),(4,(0,1,3)),(5,(0,1,3))]:
        a,b = j[:m,ids],j[:m,2]
        coef,_,rank,_ = np.linalg.lstsq(a,b,rcond=None)
        assert rank==len(ids)
        numeric = np.linalg.norm(b-a@coef)
        ref = gram(cols,ids,m)
        np.testing.assert_allclose(numeric,float(ref),atol=1e-10,rtol=1e-10)
        assert (numeric<1e-11)==(ref<D('1e-11'))
        out.append('<1e-11' if numeric<1e-11 else '%.9e'%float(ref))
    return out


def main():
    shader = runpy.run_path(str(Path(__file__).resolve().parents[1]/'acquisition/study.py'))['shade']
    with localcontext() as ctx:
        ctx.prec = 65
        zero = D(0)
        a,b = [scalar(zero,zero,D(r),zero) for r in ('.2','.8')]
        g = a[0]/b[0]
        assert max(abs(x-g*y) for x,y in zip(a[:4],b[:4]))<D('1e-60')
        assert abs(a[4]-g*b[4])>D('1e-6')
        print('matched gain %.10f fifth gap %.10f'%(float(g),float(a[4]-g*b[4])))
        print('r direction length known4 shared4 shared5')
        d = 1/D(2).sqrt()
        for r in map(D,('.2','.4','.8')):
            for label,u,v in [('axis',D(1),zero),('oblique',D('.8'),D('.6')),('diagonal',d,d)]:
                for length in map(D,('0','.1','.01','.001')):
                    print(r,label,length,*probe(shader,length*u,length*v,r))


if __name__=='__main__':
    main()
