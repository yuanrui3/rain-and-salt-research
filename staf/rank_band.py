"""Which known metadata remove every full-record match in a shared gain band?"""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import runpy
import numpy as np
from rank_time import TIMES
from ring_phase import build
from ring_decode import make
from ring_unlabelled import color
from rank_cause import tag,G

L,U = F(999,1000),F(1001,1000)


def code(x,g,m):
    return (2*m*x.numerator*g.numerator+x.denominator*g.denominator)//(2*x.denominator*g.denominator)


def exact(left,right,m):
    spans = [(L,F(2))]
    for (a,b),(c,d) in zip(left,right,strict=True):
        x,y = max(a,c),min(b,d)
        begin,end = code(x,L,m),code(y,U,m)
        possible = [(F(2*v-1,2*m)/y,F(2*v+1,2*m)/x) for v in range(begin,end+1)]
        next_spans = []
        for s,t in spans:
            for u,v in possible:
                low,high = max(s,u),min(t,v)
                if low<=U and low<high:
                    if next_spans and low<=next_spans[-1][1]:
                        next_spans[-1] = next_spans[-1][0],max(next_spans[-1][1],high)
                    else:
                        next_spans.append((low,high))
        spans = next_spans
        if not spans:
            break
    return spans


def direct(x,y,m):
    events = {L,U}
    for obs in (x,y):
        for pair in obs:
            for a in pair:
                first,last = int(L*a*m+F(1,2)),int(U*a*m+F(1,2))
                for k in range(first+1,last+1):
                    events.add(F(2*k-1,2*m)/a)
    def ok(g):
        for (a,b),(c,d) in zip(x,y,strict=True):
            v = int(max(a,c)*g*m+F(1,2))
            if min(b,d)*g*m<v-F(1,2):
                return False
        return True
    return sorted(t for t in events if ok(t))


def labels(hits,mode):
    def key(i):
        _,s,_,t = tag(i)
        u = TIMES.index(t)
        return {'time':u,'schedule':s,'joint':3*u+s}[mode]
    n = {'time':5,'schedule':3,'joint':15}[mode]
    edges = {tuple(sorted((key(i),key(j)))) for i,j in hits}
    if any(u==v for u,v in edges):
        return 'impossible'
    count,assignment,clique = color(n,edges)
    assert all(assignment[key(i)]!=assignment[key(j)] for i,j in hits)
    # Each actually reported coloring must have a matching clique lower bound.
    assert clique is not None and len(clique)==count
    return f'{count} '+''.join(map(str,assignment))+' clique '+','.join(map(str,clique))


def check(x,m,lamps):
    indices = [p for p in range(80) if p%5<lamps]
    data = x[:,:,indices,:]
    endpoints = np.empty(data.shape,dtype=np.int16)
    for idx in np.ndindex(data.shape):
        a = data[idx]
        endpoints[idx] = code(a,(L,U)[idx[-1]],m)
        assert endpoints[idx]==int(a*(L,U)[idx[-1]]*m+F(1,2))
    can = np.ones((480,480),bool)
    for p in range(len(indices)):
        a,b = endpoints[0,:,p],endpoints[1,:,p]
        can &= (a[:,0,None]<=b[:,1])&(a[:,1,None]>=b[:,0])
    hits = {}
    for i,j in np.argwhere(can):
        i,j = int(i),int(j)
        a,b = data[0,i],data[1,j]
        spans = exact(a,b,m)
        points = direct(a,b,m)
        assert bool(points)==bool(spans)
        if spans:
            assert points[0]==spans[0][0]
            assert all(any(s<=g<t for s,t in spans) for g in points)
            hits[i,j] = spans[0][0]
    times = {(tag(i)[3],tag(j)[3]) for i,j in hits}
    schedules = {(tag(i)[1],tag(j)[1]) for i,j in hits}
    offsets = [abs(t-u) for t,u in times if t!=u]
    print('design',m,lamps,'timed',len(hits),'distinct',len({(i%96,j%96) for i,j in hits}),
          'time_pairs',len(times),'schedule_pairs',len(schedules),'min_positive',min(offsets,default='none'))
    for req in range(16):
        keys = [(i,j) for i,j in hits if all(not (req>>k&1) or a==b
                for k,(a,b) in enumerate(zip(tag(i),tag(j))))]
        if keys:
            i,j = min(keys)
            print('require',req,len(keys),TIMES[i//96],TIMES[j//96],i%96,j%96,hits[i,j])
        else:
            print('require',req,0)
    for mode in ('time','schedule','joint'):
        print('labels',mode,labels(hits,mode))
    return hits


def main():
    a = F(119,510)
    b = F(121,510)/F(4001,4000)
    assert exact([(a,a)],[(b,b)],255)==[(F(1),F(4001,4000))]
    assert direct([(a,a)],[(b,b)],255)==[F(1)]
    assert labels([(0,1)],'joint')=='impossible'
    study = runpy.run_path(str(Path(__file__).resolve().parents[1]/'acquisition/study.py'))
    model = study['load_model']()
    rime = study['observations']()
    times = (120,*(120+t for t in study['OFFSETS']))
    panels = [build(study,model,rime[:,times.index(t),:],s) for t in TIMES for s in range(16)]
    raw = np.array([[make(z[h,k])[2] for z in panels for k in range(6)] for h in (0,1)],dtype=object)
    for m in (255,511):
        side,full = [check(raw,m,n) for n in (4,5)]
        assert full.keys()<=side.keys()
        assert all(side[p]<=g for p,g in full.items())
        if m==255:
            assert min(side.values())==min(full.values())==G


if __name__=='__main__':
    main()
