"""Check a hidden heat difference at a matched event endpoint."""
from math import log,exp
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from transition.cell import advance,rates

B = 11.57*3.6/(4186*.025)
T = 3600/B
S = 86/(85*B)
TOL = 1e-10


def check(left,right):
    np.testing.assert_allclose(left,right,rtol=0,atol=TOL)


def event(z,length,warm=False):
    e = np.zeros((len(z),11))
    e[:,1],e[:,2],e[:,3],e[:,9] = 1,T*length,192/11 if warm else -6,50
    a,b,_,_ = rates(e)
    check(a,(172 if warm else -86)/85)
    check(b,B)
    return e


def replay(mode,control):
    state = np.array([[S,0],[3*S,0],[control*S,0],[control*S,0]])
    seconds = {'split':T,'collapsed':2*T,'exact':0}[mode]
    after = advance(state,event(state,2),seconds)
    rows = []
    if mode!='collapsed':
        half = advance(state,event(state,1),seconds)
        check(after,advance(half,event(half,1),seconds))
        rows.append((1,1,1,half))
    rows.append((1,1 if mode=='collapsed' else 2,2,after))
    warmed = advance(after,event(after,.5,True),seconds)
    rows.append((2,1,2.5,warmed))
    output = []
    for number,index,time,z in rows:
        check(z[2],z[3])
        cold,hot = z[:2,0]
        output.append((number,index,time,np.array([cold,hot,hot-cold,max(-cold,0)-max(-hot,0)])))
    return output


def reference():
    # With dimensionless time u, positive heat during cooling obeys
    # x+1 = (x0+1) exp(-u). Negative heat then falls at unit rate.
    L = log(2)
    # At the start of warming the warmer state is 2L-2. It reaches
    # zero after 1-L, then warms for L-1/2 under x'=2-x.
    warm = 2*(1-exp(.5-L))
    return {'split':[(0,1),(-1,0),(0,2/3)],
            'collapsed':[(-1,1/3),(0,8/9)],
            'exact':[(L-1,4/exp(1)-1),(L-2,2*L-2),(L-1,warm)]}


def main():
    print('solver event sample time_over_T cold_over_S warm_over_S gap_over_S thickness_over_S')
    runs = {}
    for name,expected in reference().items():
        rows = replay(name,-3)
        other = replay(name,2)
        for (e,i,t,z),(f,j,u,y),(x,w) in zip(rows,other,expected,strict=True):
            assert (e,i,t)==(f,j,u)
            check(y,z)
            check(z,S*np.array([x,w,w-x,min(w,0)-min(x,0)]))
            print(name,e,i,t,*[f'{v:.9f}' if abs(v)>TOL else '0.000000000' for v in z/S])
        runs[name] = rows
    for step,delta in [(-2,1/3),(-1,2/9)]:
        difference = runs['collapsed'][step][-1]-runs['split'][step][-1]
        check(difference,S*np.array([0,delta,delta,0]))
        assert difference[2]>.1*S


if __name__=='__main__':
    main()
