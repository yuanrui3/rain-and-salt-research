"""Independent component sums, arc evaluation and projected cell controls."""
from contextlib import redirect_stdout
from fractions import Fraction as F
from io import StringIO
from math import comb,cos,lcm,pi,sin
from pathlib import Path
import numpy as np
import sky_circle as c


def matrix_from_cells(fields,w):
    # Polarize sums of squares rather than accumulating component products.
    den = lcm(*(v.denominator for v in w))
    weights = [int(v*den) for v in w]
    gram = [[F(0)]*3 for _ in range(3)]
    for sign,field in zip((-1,1),fields,strict=True):
        scale = max(float(x).as_integer_ratio()[1] for x in field.flat)
        factor = F(sign,den*scale**2*16*25)
        columns = []
        for sample in field:
            for cells in zip(*sample,strict=True):
                col = []
                for a,b,x,y in zip(*cells,strict=True):
                    vals = [int(float(v)*scale) for v in (a,b,x,y)]
                    col.append((vals[2]-vals[0])-(vals[3]-vals[1]))
                columns.append(col)
        def squared(i,j):
            return sum(weights[t//16]*(r[i]+r[j])**2 for t,r in enumerate(columns))
        diag = [squared(i,i)//4 for i in range(3)]
        for i in range(3):
            for j in range(3):
                gram[i][j] += factor*F(squared(i,j)-diag[i]-diag[j],2)
    return gram


def arc_checks(matrix):
    for k in range(4):
        for j,p in enumerate(c.curves(matrix,k)):
            b = c.bernstein(p)
            for u in (F(0),F(1,11),F(1,3),F(1,2),F(3,4),F(1)):
                x,y = (1-u*u)/(1+u*u),2*u/(1+u*u)
                X,Y = ((x,y),(-y,x),(-x,-y),(y,-x))[k]
                expected = c.sky.poly(c.sky.forms(matrix,(3*X,3*Y,4))[j],F(1,20))
                val = sum(v*comb(4,i)*(1-u)**(4-i)*u**i for i,v in enumerate(b))
                assert val==expected*(1+u*u)**2


def sample(fields,w,matrix,mode,kind):
    weights = np.array(w,float)
    z = np.array([0.,0.,1.])
    def score(direction):
        energies = []
        for normals in fields:
            response = np.maximum(0,normals@direction)
            drift = (response[:,0]-response[:,2])-(response[:,1]-response[:,3])
            energies.append(weights @ np.mean(drift**2,axis=1))
        return energies[1]-energies[0]
    overhead = score(z)
    mat = np.array(matrix,float)*25
    for deg in range(360):
        theta = deg*pi/180
        v = np.array([.6*cos(theta),.6*sin(theta),.8])
        mix = .95*z+.05*v
        combined = score(mix)
        separate = .95*overhead+.05*score(v)
        assert abs(combined - mix@mat@mix)<1e-18
        assert abs(separate - (.95*(z@mat@z)+.05*(v@mat@v)))<1e-18
        assert combined>0 and (separate<0)==(mode=='continuous' and kind=='transfer')


def controls():
    # x^2+y^2-4xy is positive at all four axis directions and negative at 45 degrees.
    for k in range(4):
        p = c.quadratic(((1,-2,0),(-2,1,0),(0,0,0)),c.arc(k))
        assert p[0]>0 and sum(p)>0
        labels = {row[2] for row in c.leaves(c.bernstein(p))}
        assert labels==({'H','L','?'} if k%2==0 else {'H'})
    tangent = list(c.leaves(c.bernstein((1,-4,4,0,0))))
    assert sum(r[2]=='?' for r in tangent)==2
    assert all(r[0]<=F(1,2)<=r[1] for r in tangent if r[2]=='?')
    assert all(r[2]!='L' for r in tangent)
    for sign,name in ((1,'H'),(-1,'L')):
        assert list(c.leaves(c.bernstein((sign,0,0,0,0))))==[(0,1,name,sign,sign,0)]


def verify():
    controls()
    for mode,kind,matrix,fields,w in c.matrices():
        assert matrix_from_cells(fields,w)==matrix
        arc_checks(matrix)
        sample(fields,w,matrix,mode,kind)
        for j in (0,1):
            counts,depth,rows = c.summary(matrix,j)
            target = j==1 and mode=='continuous' and kind=='transfer'
            assert counts==([0,6,0] if target else [4,0,0])
            assert depth==int(target)
            for k in range(4):
                leaf = [(a,b) for arc,a,b,*_ in rows if arc==k]
                assert leaf[0][0]==0 and leaf[-1][1]==1
                assert all(x[1]==y[0] for x,y in zip(leaf,leaf[1:]))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
    buf = StringIO()
    with redirect_stdout(buf):
        c.report()
    assert buf.getvalue() in Path(__file__).with_name('SkyCircle.md').read_text()
    print(buf.getvalue(),end='')
