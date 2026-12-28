"""Retrospective decomposition at registered sites. Run from the repository root."""
from pathlib import Path
from math import dist, fsum
import runpy
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
signal=runpy.run_path(str(ROOT/'restart/audit.py'))['signal']
ice=runpy.run_path(str(ROOT/'materials/ice.py'))
EPS=1e-12

def scalar(t):
    out={}
    for y in range(-6,7):
        for x in range(-8,9):
            base=int(y>=0)*(2 if x<=0 else 4)
            extra=int(4*x*x+9*y*y<=144)*(4 if x<=0 else 8)
            a,b=[max(0,u+8-t)/16 for u in (base,base+extra)]
            n,r=signal(x,y,a)
            m,s=signal(x,y,b)
            out[x,y]=(b-a,abs(s-r),dist(n,m))
    return out

def array(t):
    xy=np.indices((17,13)).reshape(2,-1).T[::-1]-[8,6]
    x,y=xy.T
    a=.25*(y>=0)
    b=a+.5*((x/6)**2+(y/4)**2<=1)
    layers=[]
    for z in [a,b]:
        z[x<=0]*=.5
        np.maximum(0,z-(t-8)*.0625,out=z)
        layers.append(ice['evaluate']((xy+[8.5,6.5])/[17,13],z,100,z>0))
    delta=layers[1]-layers[0]
    data=np.column_stack([b-a,abs(delta[:,3]),np.linalg.norm(delta[:,:3],axis=1)])
    return {tuple(k):v for k,v in zip(xy,data,strict=True)},set(map(tuple,xy[(a>0)^(b>0)]))

def verify(a,b):
    assert a.keys()==b.keys() and len(a)==221
    for k in a:
        assert a[k][0]==b[k][0]
        assert all(abs(u-v)<=EPS for u,v in zip(a[k],b[k],strict=True))

def mean(row,sites,i):
    return fsum(row[k][i] for k in sites)/len(sites)

def main():
    data={}
    edge={}
    rows=(ROOT/'restart/results.txt').read_text().splitlines()[2:]
    for t in (10,12):
        a=scalar(t)
        b,edge[t]=array(t)
        verify(a,b)
        assert edge[t]=={(x,y) for x,y in a if 4*x*x+9*y*y<=144 and
                         ((x<=0 and (y>=0 or t==10)) or (x>0 and (y<0 or t==12)))}
        for bad in [dict(list(b.items())[1:]),{k:b[(k[0],-k[1])] for k in b}]:
            try:
                verify(a,bad)
            except AssertionError:
                pass
            else:
                raise AssertionError('misregistration accepted')
        for g,sites in [('all',set(a)),('unequal',edge[t])]:
            fields,=[r.split() for r in rows if r.startswith(str(t)+' lost ') and r.split()[6]==g]
            assert int(fields[7])==len(sites)
            for i in range(3):
                assert abs(mean(a,sites,i)-float(fields[8+i]))<=5.01e-10
        data[t]=a
    old,new=edge[10],edge[12]
    print('group n metric 10s 12s change lower tie higher')
    for label,sites in [('fixed',old),('remain',old&new),('exit',old-new),('enter',new-old),('union',old|new)]:
        for i,name in enumerate(['film','roughness','normal']):
            u,v=[mean(data[t],sites,i) for t in (10,12)]
            d=[data[12][k][i]-data[10][k][i] for k in sites]
            print(label,len(sites),name,*(f'{q:.12f}' for q in (u,v,v-u)),
                  sum(q< -EPS for q in d),sum(abs(q)<=EPS for q in d),sum(q>EPS for q in d))
    for i,name in enumerate(['film','roughness','normal']):
        u,v=[mean(data[t],edge[t],i) for t in (10,12)]
        print('moving 54->56',name,*(f'{q:.12f}' for q in (u,v,v-u)))
if __name__=='__main__':
    main()
