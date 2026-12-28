"""Direct knot evaluation, exact witnesses and explicit light replay."""
from fractions import Fraction as F
from math import fsum
from io import StringIO
from contextlib import redirect_stdout
from lamp_cohort_shift import HERE,endpoint,render,np,TRANSFERS,TOL,source,run,main,scan

def independent(seed):
    raw=[]
    for t in (11,12):
        a,b=[endpoint(t,1,True,f)[3] for f in (False,True)]
        raw.append(((a*b)>0,render(b,seed)[:,:12]-render(a,seed)[:,:12]))
    (old,x),(keep,y)=raw
    z=np.vstack([x[keep],x[old&~keep],y[keep]])
    # Drop unchanged coordinates, retaining the original denominators.
    ix=np.repeat([0,1,2],[56,54,56])
    active=np.any(z!=0,axis=1)
    ix,z=ix[active],z[active]
    a=np.array([fsum(row) for row in z])
    b=np.array([z[:,j]-z[:,i] for i,j in TRANSFERS])
    knots=np.divide(-a,b,out=np.zeros_like(b),where=b!=0)
    k=np.column_stack((np.zeros(len(b)),np.sort(knots.clip(0.,1.),axis=1),np.ones(len(b))))
    values=abs(a+k[:,:,None]*b[:,None,:])/12
    retained,exiting,late=[values[:,:,ix==j].sum(axis=2) for j in range(3)]
    scores=np.stack([late/56-(retained+exiting)/110,(retained-late)/56],axis=2)-TOL
    got,final=run(seed)
    assert np.array_equal(final,scores[:,-1]<=0)
    assert np.array_equal(np.isfinite(got),(scores<=0).any(axis=1))
    for i,j in zip(*np.where(np.isfinite(got))):
        m=(scores[i,:,j]<=0).argmax()
        assert m>0
        u,v=scores[i,m-1:m+1,j]
        where=(k[i,m]*u-k[i,m-1]*v)/(u-v)
        assert 0<=got[i,j]<=1 and abs(where-got[i,j])<1e-10
    return got,final

def exact(seed,i,j,channel):
    z,coeff=source(seed)
    pairs=[(sum(map(F,row)),F(row[j])-F(row[i])) for row in z]
    points=sorted({F(0),F(1)}|{-a/b for a,b in pairs if b and 0<-a/b<1})
    def score(t):
        return sum(int(c)*abs(a+t*b) for (a,b),c in zip(pairs,coeff[:,channel]))-F(12*56*110,10**12)
    left=points[0]
    for right in points[1:]:
        lo,hi=score(left),score(right)
        assert lo>0
        if hi<=0:
            root=(right*lo-left*hi)/(lo-hi)
            assert score(root)==0
            return float(root)
        left=right
    raise AssertionError('no crossing')

def replay(seed,i,j,f):
    w=np.ones(12)/12
    w[i]-=f/12
    w[j]+=f/12
    rows=[]
    for t in (11,12):
        a,b=[endpoint(t,2,True,k)[3] for k in (False,True)]
        x,y=[render(z,seed)[:,:12]@w for z in (a,b)]
        rows.append(((a>0)&(b>0),abs(x-y)))
    (old,x),(keep,y)=rows
    return y[keep].mean()-x[old].mean(),(x[keep]-y[keep]).mean()

assert __debug__
# |1-2f| exceeds 1/2 at the endpoints but fails inside.
first,last=scan(np.array([1.]),np.array([[-2.]]),np.array([[1.]]),.5)
assert first.item()==.25 and not last.item()
with redirect_stdout(StringIO()) as buf:
    main()
assert buf.getvalue()==(HERE/'lamp-cohort-shift.txt').read_text()
results=[independent(seed) for seed in range(201)]
for line in buf.getvalue().splitlines()[1:]:
    group,label,total,ever,end,recovered,*fields=line.split()
    ids=range(201) if group=='all' else [100]
    channels={'observed':[0],'retained':[1],'either':[0,1]}[label]
    cases=[(min((results[s][0][k,h],h) for h in channels),s,i,j,
            any(results[s][1][k,h] for h in channels)) for s in ids for k,(i,j) in enumerate(TRANSFERS)]
    losses=[r for r in cases if np.isfinite(r[0][0])]
    assert len(cases)==int(total) and len(losses)==int(ever)
    assert sum(r[-1] for r in cases)==int(end) and sum(not r[-1] for r in losses)==int(recovered)
    if not losses:
        assert fields==['na']*5
        continue
    (f,h),s,i,j,_=min(losses)
    assert list(map(int,fields[:3]))==[s,i+1,j+1]
    root=exact(s,i,j,h)
    assert max(abs(root-v) for v in (f,float(fields[3]),12*float(fields[4])))<1e-10
    assert abs(replay(s,i,j,root)[h]-TOL)<1e-14
    assert replay(s,i,j,root-1e-6)[h]>TOL>replay(s,i,j,root+1e-6)[h]
