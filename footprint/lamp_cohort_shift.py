"""Follow the affine contrast between every pair of lamp-weight knots."""
from itertools import permutations
from lamp_cohort import HERE,sha256,endpoint,render,np,TOL

PLAN='ae200c1bab26a2121c4a7c4fb428eb80bcefbeace9f8a4f140dea339db337362'
TRANSFERS=list(permutations(range(12),2))

def source(seed):
    rows=[]
    weights=[]
    for t in (11,12):
        a,b=[endpoint(t,8,True,f)[3] for f in (False,True)]
        z=render(b,seed)[:,:12]-render(a,seed)[:,:12]
        keep=(a>0)&(b>0)
        rows.append((keep,z))
    (old,x),(new,y)=rows
    for i in np.where(old)[0]:
        weights.append((-56,110 if new[i] else 0))
    weights.extend([(110,-110)]*56)
    vals=np.vstack((x[old],y[new]))
    used=np.any(vals!=0,axis=1)
    return vals[used],np.array(weights)[used]

def scan(a,b,coeff,cut):
    # a is the common intercept. Each row in b represents one transfer.
    base=np.abs(a)@coeff-cut
    assert np.all(base>0)
    sign=np.where(a==0,np.sign(b),np.sign(a))
    slope=(sign*b)@coeff
    roots=np.divide(-a,b,out=np.full_like(b,2.),where=b!=0)
    knots=np.where((roots>0)&(roots<1),roots,1.)
    order=np.argsort(knots,axis=1)
    t=np.take_along_axis(knots,order,axis=1)
    jumps=(2*abs(b)[:,:,None]*coeff)[np.arange(len(b))[:,None],order]
    slopes=np.concatenate([slope[:,None,:],slope[:,None,:]+np.cumsum(jumps,axis=1)],axis=1)
    edges=np.column_stack((np.zeros(len(b)),t,np.ones(len(b))))
    gain=np.diff(edges,axis=1)[:,:,None]*slopes
    scores=np.concatenate([np.broadcast_to(base,(len(b),1,len(base))),base+np.cumsum(gain,axis=1)],axis=1)
    assert np.max(abs(scores[:,-1]-(abs(a+b)@coeff-cut)))<1e-9
    lost=scores<=0
    first=np.full_like(slope,np.inf)
    i,j=np.where(lost.any(axis=1))
    h=lost.argmax(axis=1)[i,j]-1
    first[i,j]=edges[i,h]-scores[i,h,j]/slopes[i,h,j]
    return first,lost[:,-1]

def run(seed):
    z,c=source(seed)
    donor,recipient=np.array(TRANSFERS).T
    return scan(z.sum(axis=1),(z[:,recipient]-z[:,donor]).T,c,12*56*110*TOL)

def main():
    assert __debug__ and sha256((HERE/'LampCohortShiftPlan.md').read_bytes()).hexdigest()==PLAN
    first,end=map(np.array,zip(*(run(i) for i in range(201))))
    print('group condition total ever end recovered phase donor recipient f total_share')
    for name,ids in [('all',np.arange(201)),('original',np.array([100]))]:
        for k,label in enumerate(['observed','retained','either']):
            events=first[ids,:,k] if k<2 else first[ids].min(axis=2)
            final=end[ids,:,k] if k<2 else end[ids].any(axis=2)
            ever=np.isfinite(events)
            assert not (final&~ever).any()
            i,j=np.unravel_index(events.argmin(),events.shape)
            f=events[i,j]
            a,b=TRANSFERS[j]
            fields=[ids[i],a+1,b+1,f'{f:.12f}',f'{f/12:.12f}'] if ever.any() else ['na']*5
            print(name,label,events.size,ever.sum(),final.sum(),(ever&~final).sum(),*fields)

if __name__=='__main__':
    main()
