"""Independent scalar reconstruction for an existing synthetic tie."""
from itertools import product
from math import exp,log,sqrt
from pathlib import Path
from fractions import Fraction as F
import runpy
import numpy as np

root = Path(__file__).resolve().parents[1]
material = runpy.run_path(str(root/'materials/ice.py'))
model = material['load_model']()
uv = np.array([((i+.5)/4,(j+.5)/4) for i,j in product(range(4),repeat=2)])
coords = [2,3,4,22,32,41,61]
target = [61,61,62,61,62,62,62]


def frost(order,s,t):
    r = .25
    for z in order:
        if z=='A':
            r = .9+(r-.9)*exp(-.23)
        else:
            r *= exp(-.87)
    factor = [1-.55*2/3,(1-.55/6)**4,exp(-.55*2/3)][s]
    return .85*r*factor*exp(-.55*t/3600)


def light(normal,rough,p):
    x,y,z = normal[p//4,:3]
    r = rough[p//4,3]
    side = [x,-x,y,-y][p%4]
    return (.6*side+.8*z)*(.3+.5*exp(2*(1-r*r)/(r*r)*log((side+3*z)/sqrt(10))))


values = {}
for t,sec in enumerate((15,85,120,155,225)):
    for order,surf,s in product(('AB','BA'),range(16),range(3)):
        state = frost(order,s,sec)
        mat = [material['evaluate'](uv,state,surf,1,model,mode) for mode in ('reference','neural')]
        for n,r in product(range(2),repeat=2):
            values[order,n,r,48*t+3*surf+s] = [light(mat[n],mat[r],p) for p in coords]
assert len(values)==1920


def interval(row):
    lower = max([F(999,1000)]+[F(100*(2*k-1),510*101)/F(float(v)) for k,v in zip(target,row)])
    upper = min(F(100*(2*k+1),510*99)/F(float(v)) for k,v in zip(target,row))
    if lower<upper and lower<=F(1001,1000):
        return lower,min(upper,F(1001,1000))


hits = {}
for order,n,r in product(('AB','BA'),range(2),range(2)):
    ok = {i:interval(values[order,n,r,i]) for i in range(0,240,3)}
    hit = [i for i,v in ok.items() if v]
    hits[order,n,r] = set(hit)
    print(order,n,r,'one_step',len(hit),'first',hit[:3])
    if order=='AB' and (n,r)!=(1,0):
        assert 0 in hit
    if order=='BA' and (n,r)==(0,1):
        assert 222 in hit
        print('template222',*[f'{float(a):.9f}' for a in ok[222]])

def wide(order,n,r):
    rows = [values[order,n,r,i] for i in range(240)]
    def rounded(factor):
        return np.array([[int(F(float(x))*factor+F(1,2)) for x in row] for row in rows])
    return rounded(F(255*999*99,100000)),rounded(F(255*1001*101,100000))


for m,n in product(range(2),repeat=2):
    for order,opp in [('AB','BA'),('BA','AB')]:
        a,b = wide(order,m,m)
        c,d = wide(opp,n,1-n)
        same = np.equal.outer(np.arange(240)%3,np.arange(240)%3)
        test = same & np.all((a[:,None,:]<=d)&(b[:,None,:]>=c),axis=-1)
        i,j = np.nonzero(test)
        assert set(zip(i,j))==set(product(hits[order,m,m],hits[opp,n,1-n]))
        print('screen',m,n,order,len(i),len(set(i)),len(set(j)),sorted(set(map(int,j)))[:5])
