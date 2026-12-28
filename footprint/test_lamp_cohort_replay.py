"""Independent site reconstruction, second light calculation and archive checks."""
from fractions import Fraction as F
from lamp_cohort_replay import decision,margins
from lamp_cohort_fixture import HERE,saved,np,source
from lamp_cohort_shift import source as live
from test_lamp_cohort import light,oracle,grid,uv,evaluate,NET

assert __debug__
frozen=saved()
lines=iter((HERE/'lamp-cohort-inputs.txt').read_text().splitlines())
vector=scalar=0.
for seed in range(201):
    candidates,coeff=source(seed)
    current,weights=live(seed)
    assert np.array_equal(coeff,weights)
    vector=max(vector,float(abs(candidates-current).max()))
    for t in (11,12):
        a,b=[np.array([oracle(x,y,t,True,first)/32 for x,y in grid]) for first in (0,1)]
        fields=[evaluate(uv,z,seed,z>0,NET) for z in (a,b)]
        x,y=[np.array([light(row)[:12] for row in field]) for field in fields]
        array=np.zeros((221,12))
        indices=np.flatnonzero(((a>0)&(b>0)&(a!=b))[::-1])
        assert len(indices)==(41 if t==11 else 24)
        for i in indices:
            s,time,index,*vals=map(int,next(lines).split())
            assert (s,time,index)==(seed,t,i) and len(vals)==12
            array[i]=[float(F(v,2**60)) for v in vals]
        assert np.array_equal(array,frozen[seed,t-11])
        equal=(a==b)
        assert np.array_equal(x[equal],y[equal])
        active=(a>0)&(b>0)
        scalar=max(scalar,float(abs((y-x)[active]-array[::-1][active]).max()))
assert next(lines,None) is None
a,b=margins()
for delta in (vector,scalar):
    assert decision(F(delta))==(True,True)
    assert delta<=1e-13
assert decision(a/2)[0]==False and decision(-b/2)[1]==True
for k,expected in [(13,True),(12,False)]:
    assert decision(F(1,10**k))==(expected,expected)
print('live maximum errors',vector,scalar)
