"""Attribute the change in an absolute-error comparison to moving targets."""
from fractions import Fraction as F
from reader_reference_cross import HERE,build,sha256,np

PLAN='2ed6d29b60d6616b28eb2f2eca3d37ffc503c92ca8aabe2025bc74f5ac5d4473'
EPS=F(1,10**9)

def cases(targets,q):
    def contrasts(z):
        ice=np.maximum(-z[:,:,0],0.)
        return ice[:,::2]-ice[:,1::2]
    a,b=map(contrasts,(q['main'],q['both']))
    x,y=map(contrasts,(targets[10,10],targets[2,2]))
    return [tuple(F(float(v)) for v in (a[i,j],b[i,j],x[i,0],y[i,0]))
            for i in range(164) for j in range(2)]

def direct(row,t):
    a,b,x,y=row
    target=x+(y-x)*t
    return abs(b-target)-abs(a-target)

def projected(row):
    a,b,x,y=row
    def clip(t):
        return max(min(a,b),min(t,max(a,b)))
    return (2 if a>=b else -2)*(clip(y)-clip(x))

def avg(rows,t):
    return sum(direct(r,t) for r in rows)/len(rows)

def graph(rows):
    knots={F(0),F(1)}
    for a,b,x,y in rows:
        if y!=x:
            for w in a,b:
                u=(w-x)/(y-x)
                if 0<u<1:
                    knots.add(u)
    return [(t,avg(rows,t)) for t in sorted(knots)]

def intervals(vertices,eps):
    assert eps>=0
    parts=[]
    for (a,v),(b,w) in zip(vertices,vertices[1:]):
        assert a<b
        if v==w:
            if abs(v)>eps:
                continue
            lo,hi=a,b
        else:
            roots=sorted(a+(b-a)*(y-v)/(w-v) for y in (-eps,eps))
            lo,hi=max(a,roots[0]),min(b,roots[1])
            if lo>hi:
                continue
        if parts and parts[-1][1]==lo:
            parts[-1]=(parts[-1][0],hi)
        else:
            parts.append((lo,hi))
    return parts

def choice(v):
    return int(v>EPS)-int(v< -EPS)

def bypair(rows,t):
    return [avg(rows[j:j+2],t) for j in range(0,len(rows),2)]

def fmt(v):
    return f'{float(v):.12e}'

def output(rows):
    assert len(rows)==328
    p,q=bypair(rows,0),bypair(rows,1)
    labels=[choice(a)!=choice(b) for a,b in zip(p,q,strict=True)]
    totals=[sum(p)/164,sum(q)/164]
    delta=[projected(r) for r in rows]
    assert delta==[direct(r,1)-direct(r,0) for r in rows]
    assert sum(delta)/328==totals[1]-totals[0]
    print('mm old_mean new_mean shift',*map(fmt,[*totals,totals[1]-totals[0]]))
    print('changed_gap early late pair',*(sum(abs(t)>EPS for t in v) for v in
          [delta[::2],delta[1::2],[(b-a) for a,b in zip(p,q,strict=True)]]))
    print('preference_changes_1based',*[i+1 for i,v in enumerate(labels) if v])
    for name,flag in [('changed',True),('same',False)]:
        ids=[j for j,v in enumerate(labels) if v==flag]
        l,r=[sum((arr[i] for i in ids),F(0))/164 for arr in (p,q)]
        print('contribution',name,len(ids),*map(fmt,[l,r,r-l]))
    for i,(src,dst) in enumerate(((p,q),(q,p))):
        start=totals[i]
        assert choice(start)!=0
        one=[start+(b-a)/164 for a,b in zip(src,dst,strict=True)]
        switches=[j+1 for j,v in enumerate(one) if choice(v)==-choice(start)]
        print('single',i,len(switches),'ties',sum(choice(v)==0 for v in one),'positions',*switches)
        for name,flag in [('changed',True),('same',False)]:
            value=sum(b if v==flag else a for a,b,v in zip(src,dst,labels,strict=True))/164
            print('replace',i,name,fmt(value),choice(value))
    vertices=graph(rows)
    print('segments',len(vertices)-1)
    for key,eps in [('band',EPS),('zero',F(0))]:
        pieces=intervals(vertices,eps)
        print(key,len(pieces))
        for lo,hi in pieces:
            print(key,fmt(lo),fmt(hi))

def main():
    assert __debug__ and sha256((HERE/'ReferenceProjectionPlan.md').read_bytes()).hexdigest()==PLAN
    output(cases(*build()[2:]))

if __name__=='__main__':
    main()
