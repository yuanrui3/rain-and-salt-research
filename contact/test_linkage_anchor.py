"""Independently difference the two branch contrasts through time."""
from linkage_anchor import HERE,PLAN,sha256,c,np,setup,build,limited,gap
from test_registration_radius import check,d

assert __debug__ and sha256((HERE/'LinkageAnchorPlan.md').read_bytes()).hexdigest()==PLAN
data,bins,witness=setup()
table=c.trial.fit(*c.trial.training())
def direct(t,name,ids):
    def residual(time):
        state,target=c.ref.oracle(time)
        raw=c.render(state,name,table)
        return (raw[1,ids]-raw[0])-(target[1,ids]-target[0])
    v=residual(t)-residual(2)
    return np.array([np.abs(v[:,3]).mean(),np.sqrt((v[:,:3]**2).sum(axis=1)).mean()])

def valid(ids):
    assert sorted(ids)==list(range(221))
    assert all(d(i,j)<=1 for i,j in enumerate(ids))
    for states,_ in data.values():
        assert np.array_equal(states,states[:,ids])

valid(witness)
original={(int(a[0]),a[1]):list(map(float,a[2:4])) for line in
          (HERE/'registration.txt').read_text().splitlines()[1:] if (a:=line.split())}
rows=iter((HERE/'linkage-anchor.txt').read_text().splitlines()[1:])
for t in c.TIMES:
    values={}
    for name in c.METHODS:
        values[name]=build(data,bins,table,t,name)
        registered=direct(t,name,np.arange(221))
        c.close(registered,original[t,name])
        fixed=direct(t,name,witness)
        for j,label in enumerate('RN'):
            row=next(rows).split()
            assert row[:3]==[str(t),name,label]
            low,high=map(float,row[5:7])
            c.close([registered[j],fixed[j]],list(map(float,row[3:5])))
            for sign,expected in [(1,low),(-1,high)]:
                matrix=[(a[:,:,j]*sign,u) for a,u in values[name]]
                value,ids=limited(bins,matrix,1,check)
                valid(ids)
                c.close(float(-sign*value),expected)
                c.close(direct(t,name,ids)[j],expected)
            if t in (2,3):
                c.close(low,high)
            if t>=14:
                assert registered[j]==0 and fixed[j]>1e-12
    time,kind,z,order=next(rows).split()
    assert time==str(t) and kind=='gap'
    ids=list(map(int,order.split(',')))
    valid(ids)
    best,_=limited(bins,gap(values['table'],values['neural'],1),1,check)
    c.close(float(z),float(best))
    c.close(float(z),direct(t,'table',ids)[1]-direct(t,'neural',ids)[1])
    if t in (3,7,8):
        assert best<0
assert not list(rows)
