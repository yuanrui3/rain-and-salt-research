"""Independent checks of matching certificates and contrasts after row rotation."""
from itertools import permutations,combinations
from fractions import Fraction
from registration import HERE,PLAN,sha256,c,np,align,score,bounds

assert __debug__ and sha256((HERE/'RegistrationPlan.md').read_bytes()).hexdigest()==PLAN
for ids in ([0,1],[0,0,2],[0,1,3]):
    try:
        align(ids,np.arange(len(ids)),3)
    except ValueError:
        continue
    raise AssertionError('invalid key accepted')
assert align([2,0,1],np.array([9,7,8]),3).tolist()==[7,8,9]

def certificate(x,scale,sign,p,u,v):
    n=len(x)
    assert sorted(p)==list(range(n))
    cost=0
    for i,row in enumerate(x):
        for j,z in enumerate(row):
            a,b=float(z).as_integer_ratio()
            assert scale%b==0
            val=a*(scale//b)*sign
            assert u[i]+v[j]<=val
            if p[i]==j:
                cost+=val
    assert cost==sum(u)+sum(v)

rng=np.random.default_rng(19)
for n in range(1,7):
    for x in (np.zeros((n,n)),rng.integers(0,4,(n,n))/8,rng.random((n,n))):
        values=[sum(Fraction(float(x[i,j])) for i,j in enumerate(p))
                for p in permutations(range(n))]
        assert bounds(x,certificate)==[min(values),max(values)]

original={(int(a[0]),a[1]):np.array(a[2:6],float) for line in (HERE/'results.txt').read_text().splitlines()
          if len(a:=line.split())>1 and a[1] in c.METHODS and a[0].isdigit() and len(a)==10}
assert len(original)==45
lines=(HERE/'registration.txt').read_text().splitlines()[1:]
assert len(lines)==45
table=c.trial.fit(*c.trial.training())
for t in c.TIMES:
    states,target=c.ref.oracle(t)
    ids=[]
    for i,key in enumerate(states.T):
        same=np.flatnonzero((states.T==key).all(axis=1))
        later=same[same>i]
        ids.append(later[0] if len(later) else same[0])
    assert sorted(ids)==list(range(221))
    per_method=[]
    for method in c.METHODS:
        pred=c.render(states,method,table)
        row=lines.pop(0).split()
        assert row[:2]==[str(t),method]
        result=np.array(row[2:],float)
        c.close(result,score(states,pred,target,certificate))
        for selection,j in ((np.arange(221),0),(ids,2)):
            response=pred[1,selection]-pred[0]-(target[1,selection]-target[0])
            actual=np.array([abs(response[:,3]).mean(),np.sqrt((response[:,:3]**2).sum(axis=1)).mean()])
            c.close(actual,result[j:j+2])
            endpoint=c.distances(np.stack([pred[0]-target[0],pred[1,selection]-target[1,selection]])).mean((0,1))
            np.testing.assert_allclose(endpoint,original[t,method][:2],atol=5.01e-10,rtol=0)
            assert np.all(result[[4,6]]<=actual+1e-12) and np.all(result[[5,7]]>=actual-1e-12)
        np.testing.assert_allclose(result[:2],original[t,method][2:],atol=5.01e-10,rtol=0)
        if t==2:
            assert not result[:2].any() and (result[2:4]>1e-12).all()
        if t==8 and method=='neural':
            assert (result[2:4]>result[:2]+1e-12).all()
        if t>=12:
            c.close(result[[4,6]],result[[5,7]])
        if t>=14:
            assert not result.any()
        per_method.append(result)
    for a,b in combinations(per_method,2):
        for j in [0,1]:
            x,y=a[j]-b[j],a[j+2]-b[j+2]
            assert min(abs(x),abs(y))<=1e-12 or x*y>0
