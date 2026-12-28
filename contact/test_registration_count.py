"""Certify count bounds without following the secant iteration."""
from registration_count import HERE,PLAN,sha256,c,np,matrices,gap,limited,EPS,Fraction,penalize,frontier
from test_registration_radius import check,d
assert __debug__ and sha256((HERE/'RegistrationCountPlan.md').read_bytes()).hexdigest()==PLAN

# A disconnected four-cycle choice leaves a strict gap in the even-count relaxation.
toy=[(0,Fraction(-1),None),(4,Fraction(3),None)]
def opt(price):
    return max(toy,key=lambda z:z[1]-price*z[0])
_,lo,hi,*_=frontier(*toy,opt,Fraction(0),4)
assert (lo,hi[0])==(2,4)

table=c.trial.fit(*c.trial.training())
rows=(HERE/'registration-count.txt').read_text().splitlines()[1:]
for t,row in zip([3,7,8],rows,strict=True):
    time,steps,low,high,score,price,ceiling,optimum,witness=row.split()
    p,b=Fraction(price),Fraction(ceiling)
    assert int(time)==t and 0<int(steps)<=221 and low==high and p>0
    states,target=c.ref.oracle(t)
    groups,values=matrices(states,target,table)
    costs=gap(values['table'],values['neural'],1)
    result,_=limited(groups,penalize(costs,p),1,check)
    assert 221*result==b
    assert b+(int(low)-2)*p<=221*EPS<b+int(low)*p
    def audit(text):
        ids=list(map(int,text.split(',')))
        assert sorted(ids)==list(range(221)) and np.array_equal(states[:,ids],states)
        assert max(d(i,j) for i,j in enumerate(ids))<=1
        moves=[(i,j) for i,j in enumerate(ids) if i!=j]
        assert all(i%2!=j%2 for i,j in moves)
        assert sum(i%2 for i,j in moves)*2==len(moves)
        def error(name):
            raw=c.render(states,name,table)
            response=(raw[1,ids]-raw[0])-(target[1,ids]-target[0])
            return np.linalg.norm(response[:,:3],axis=1).mean()
        exact=Fraction()
        for g,(a,s) in zip(groups,costs,strict=True):
            for i,r in enumerate(g):
                exact-=Fraction(a[i,g.index(ids[r])],s)
        c.close(float(exact/221),error('table')-error('neural'))
        return len(moves),exact
    n,total=audit(optimum)
    assert total-n*p==b
    n,total=audit(witness)
    assert n==int(high) and total>221*EPS and f'{float(total/221):.14e}'==score
