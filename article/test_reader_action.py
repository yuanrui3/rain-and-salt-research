"""Direct scalar reconstruction of the two interventions and chord bounds."""
from math import sqrt,fsum,dist,hypot,sin,cos,asin
from statistics import mean
from reader_sphere import HERE,TIMES,chord,np,decompose
from reader_action import histories
from replay import evaluate,NET

def close(a,b):
    assert abs(a-b)<=1e-12,(a,b)

def dot(a,b):
    return fsum(x*y for x,y in zip(a,b,strict=True))

def minus(a,b):
    return tuple(x-y for x,y in zip(a,b,strict=True))

def film(x,y,t,stamp,wash):
    f=0.25 if y>=0 else 0.
    for tick in (3,7):
        if tick==wash and x<=0:
            f*=.5
        if tick==stamp and (2*x)**2+(3*y)**2<=144:
            f+=.5
    for tick in range(9,t+1):
        f=0 if tick>=14 else max(0.,f-.0625)
    return f

def coplanar(u,v):
    a,b=2*asin(u/2),2*asin(v/2)
    return dist((cos(a),sin(a)),(cos(b),-sin(b)))

def values():
    for u,v,w in [(0.,1.,1.),(1.,1.,sqrt(3)),(2.,2.,0.),(2.,0.,2.)]:
        close(chord(u,v),w)
        close(coplanar(u,v),w)
    center=[1.,0.,0.]
    point=[.5,sqrt(.75),0.]
    _,_,m,r,_=decompose(np.array([[point],[center],[point]]))
    close(m[0],2-sqrt(3))
    close(r[0],sqrt(3))
    rows=iter((HERE/'reader-action.txt').read_text().splitlines()[2:])
    normals=iter((HERE/'reader-sphere.txt').read_text().splitlines()[1:])
    assert TIMES==(10,12,13,14,16)
    for t in TIMES:
        shared=set()
        omission=set()
        changed=set()
        totals={k:[] for k in ('film','rough','normal')}
        splits=[]
        raw=histories(t)
        for x in range(-8,9):
            for y in range(-6,7):
                z=[film(x,y,t,s,w) for s,w in ((7,3),(3,7),(None,3),(None,7))]
                assert list(raw[:,(x+8)*13+y+6])==z and z[2]==z[3]
                if min(z[:2])>0: shared.add((x,y))
                if z[1]!=z[3]: omission.add((x,y))
                if z[0]!=z[1]: changed.add((x,y))
                uv=[[(x+8.5)/17,(y+6.5)/13]]
                p=[evaluate(uv,q,100,q>0,NET)[0] for q in z]
                for key,arr in [('film',[[q] for q in z]),('rough',[q[3:] for q in p]),('normal',[q[:3] for q in p])]:
                    a,b,c,d=arr
                    e,f=minus(a,b),minus(b,d)
                    direct=sqrt(max(0.,dot(e,e)+dot(f,f)+2*dot(e,f)))
                    close(direct,dist(a,c))
                    u,v=hypot(*e),hypot(*f)
                    totals[key].append((direct,u,v,u+v-direct))
                a,b,c=[q[:3]/hypot(*q[:3]) for q in p[:3]]
                u,v,w=dist(a,b),dist(b,c),dist(a,c)
                mx=coplanar(u,v)
                close(mx,chord(u,v))
                assert w<=mx+1e-12
                splits.append((u+v-w,u+v-mx,mx-w,int(u*v>0),abs(u+v-w-totals['normal'][-1][-1])))
        if t==12:
            expected={(x,y) for x in range(-8,9) for y in range(-6,7)
                      if 4*x*x+9*y*y<=144 and (x>0 or y>=0)}
            assert expected==shared==omission and len(expected)==56
        assert list(map(int,next(rows).split()))==[t,len(shared),len(omission),len(shared&omission),len(omission&changed)]
        for key,data in totals.items():
            line=next(rows).split()
            assert line[:2]==[str(t),key]
            for a,b in zip(map(mean,zip(*data)),line[2:6],strict=True):
                close(a,float(b))
            assert sum(v[3]>1e-12 for v in data)==int(line[6])
        line=next(normals).split()
        gap,forced,left,both,shift=zip(*splits)
        assert int(line[0])==t and int(line[1])==sum(both)
        for a,b in zip([mean(gap),mean(forced),mean(left),max(shift)],line[2:5]+line[6:],strict=True):
            close(a,float(b))
        if sum(both):
            assert abs(float(line[5])-fsum(forced)/fsum(gap))<1e-9
        else:
            assert line[5]=='na'
    assert next(rows,None) is next(normals,None) is None

if __name__=='__main__':
    assert __debug__
    values()
