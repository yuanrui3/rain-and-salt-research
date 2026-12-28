"""Verify rounding cells on a finite subset of the continuous proxy."""
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import runpy
import numpy as np
from rank_bounds import Q,constant as C,expbox,mul
from rank_continuum import POSITIONS,parameters,material,response
from rank_time import panels,TIMES


def dec(x):
    return D.from_float(float(x))


def sigmoid(x):
    return 1-2/(1+(2*x).exp())


def high_precision(lamps,features,weights,directions,rime,t):
    # Direct component calculation using decimal transcendentals.
    f = D('.85')*dec(rime)*(D(11)*(120-t)/72000).exp()
    x = list(map(dec,features[:8]))+[2*f-1]
    if weights:
        for j,(w,b) in enumerate(weights):
            y = [bias+sum(v*a for v,a in zip(x,row,strict=True)) for row,bias in zip(w,b,strict=True)]
            x = list(map(sigmoid,y)) if j<2 else y
        residual = x
    else:
        w = list(map(D,['.44','-.32','.18','.26']))
        h = sum(a*b for a,b in zip(w,x[4:8]))
        z = sigmoid(D('3.2')*h+D('.9')*x[-1])
        slope = [sum(w[i]*x[i]*dec(directions[i,j]) for i in range(4)) for j in range(2)]
        residual = [s*(D('.65')+D('.73')*(1-z*z)) for s in slope]
        residual.append(D('.68')*z+D('.22')*x[6]*x[0])
    a,b,c = [f*min(D('1.5'),max(D('-1.5'),v)) for v in residual]
    u,v = D('.14')*a,D('.14')*b
    length = (1+u*u+v*v).sqrt()
    r = min(D(1),max(D('.04'),D('.09')+D('.42')*f+D('.16')*c))
    for k in lamps:
        q = [u,-u,v,-v][k]
        diffuse = (3*q+4)/(5*length)
        cosine = (3+q)/(length*D(10).sqrt())
        value = diffuse*(D('.3')+D('.5')*cosine**(2*(1-r*r)/(r*r)))
        yield k,value


def code(x,m):
    return (255*m*x+50*Q)//(100*Q)


def check():
    study = runpy.run_path(str(Path(__file__).resolve().parents[1]/'acquisition/study.py'))
    from materials.ice import _features,DIRECTIONS
    model = study['load_model']()
    weights = [([list(map(dec,row)) for row in model['w'+i].T],list(map(dec,model['b'+i])))
               for i in '123']
    params = parameters(model)
    directions = [[C(float(x)) for x in row] for row in DIRECTIONS]
    initial = study['observations']()[:,0,:]
    bank = panels()
    totals = [0,0,0]
    diagnostics = outside = 0
    for s in range(16):
        features = _features(study['UV'],np.zeros(16),s)
        fixed = [[C(float(x)) for x in r[:8]] for r in features]
        for h,k,t in product(range(2),range(6),TIMES):
            r = initial[k//2,h]
            exponent = C(F(11*(120-t),72000))
            f = mul(mul(C('.85'),C(float(r))),expbox(exponent))
            expected = bank[t][h][6*s+k][-1]
            for i in range(16):
                surf = material(fixed[i],f,params if k%2 else None,directions)
                bounds = [response(surf,j) for j in range(4)]
                for j,(a,b) in enumerate(bounds):
                    for m,target in zip((99,101),expected[i*4+j][0],strict=True):
                        lo,hi = code(a,m),code(b,m)
                        assert lo<=hi
                        category = 0 if lo==hi==target else 1 if target<lo or target>hi else 2
                        totals[category] += 1
                if t in (15,120,225) and i in {p//4 for p in POSITIONS}:
                    lights = [p%4 for p in POSITIONS if p//4==i]
                    for j,v in high_precision(lights,features[i],weights if k%2 else None,DIRECTIONS,r,t):
                        diagnostics += 1
                        a,b = bounds[j]
                        outside += int(not a<=v*Q<=b)
    print('equal different unresolved',*totals)
    print('decimal_checks',diagnostics,'outside',outside)
    assert sum(totals)==2*64*192*5 and diagnostics==7*192*3
    assert outside==0


if __name__=='__main__':
    with localcontext() as ctx:
        ctx.prec = 65
        check()
