"""Check every dual and replay each witness using actual branch contrasts."""
from linkage_joint_code import HERE,PLAN,sha256,np,RADII,TIMES,EPS,c,mix
from test_linkage_tolerance import allowed_cost
from test_linkage_parity import proof
from test_linkage_code import bins,costs,replay

assert __debug__ and sha256((HERE/'LinkageJointCodePlan.md').read_bytes()).hexdigest()==PLAN
prior=[l.split() for l in (HERE/'linkage-tolerance.txt').read_text().splitlines()[1:]]
lines=[l.split() for l in (HERE/'linkage-joint-code.txt').read_text().splitlines()[1:]]
assert {int(l[0]) for l in lines}==set(RADII)
for radius in RADII:
    separate=[l for l in prior if int(l[0])==radius]
    lower=max(int(l[4]) for l in separate)
    valid=allowed_cost(radius)<=lower
    trials=[l for l in lines if int(l[0])==radius]
    assert trials[-1][-2]=='win'
    for idx,row in enumerate(trials):
        _,bound,q,code,value,x,y,status,order=row
        assert int(bound)==int(q)==lower
        if code.startswith('saved'):
            assert len(trials)==1 and order==next(l[-1] for l in separate if l[-2]=='3')
            ids=list(map(int,order.split(',')))
        else:
            assert int(code)==idx
            optimum,ids=proof(list(mix(costs,idx)),valid,radius)
            assert f'{float(optimum):.14e}'==value
            c.close(float(optimum),(idx*float(x)+(100-idx)*float(y))/100)
            if status=='win':
                assert list(ids)==list(map(int,order.split(',')))
        assert sorted(ids)==list(range(221)) and valid[np.arange(221),ids].all()
        actual=[replay(t,ids) for t in TIMES]
        c.close(actual,[float(x),float(y),float(y)])
        assert (min(actual)>1e-12)==(status=='win')==(idx==len(trials)-1)
        for t in (2,12,14,16):
            gap=replay(t,ids)
            assert np.isfinite(gap)
            if t>=12:
                c.close(gap,replay(t,np.arange(221)))
