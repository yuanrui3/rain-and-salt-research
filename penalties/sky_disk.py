"""Quadratic minimum check on a disk with certified positive boundary."""
from fractions import Fraction as F
import sky_circle as c


def disk(a,b,d,h,k,z):
    # f(x,y)=a x^2+2 b xy+d y^2+2 h x+2 k y+z
    det = a*d-b*b
    if a<=0 or det<=0:
        # A nonpositive curvature direction through every interior point.
        x,y = (1,0) if a<=0 else (-b,a)
        assert (x or y) and a*x*x+2*b*x*y+d*y*y<=0
        return 'line',None
    x,y = F(b*k-d*h)/det,F(b*h-a*k)/det
    assert a*x+b*y==-h and b*x+d*y==-k
    if x*x+y*y>=1:
        return 'boundary',None
    value = z+h*x+k*y
    assert value==a*x*x+2*b*x*y+d*y*y+2*h*x+2*k*y+z
    return 'interior',(x,y,value)


def analyze(matrix):
    signs = []
    for j in range(2):
        sign, = {r[3] for r in c.summary(matrix,j)[2]}
        assert sign in ('H','L')
        signs.append(sign)
    # Same factor of five as the original matrix construction.
    r,v = 3*c.T,5-c.T
    axis = [r,r,v]
    direction = 1 if signs[0]=='H' else -1
    args = [direction*matrix[i][j]*axis[i]*axis[j]
            for i,j in ((0,0),(0,1),(1,1),(0,2),(1,2),(2,2))]
    method,point = disk(*args)
    return signs,method,point


def report():
    for mode,kind,matrix,_,_ in c.matrices():
        signs,method,point = analyze(matrix)
        outcome = 'strict' if point is None or point[-1]>0 else 'tie' if point[-1]==0 else 'reversal'
        print(mode,kind,*signs,method,outcome)


if __name__=='__main__':
    report()
