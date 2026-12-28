"""Negative controls for split identity, shared support and report precision."""
from calibration_audit import training,testing,validate,verify,np,ice,independent,HERE,main
from contextlib import redirect_stdout
from io import StringIO

def reject(fn,*args):
    try:
        fn(*args)
    except AssertionError:
        return
    raise AssertionError('altered fixture passed')

assert __debug__
a,b=training(),testing()
points=validate(a,b)
seed,f,uv,mask,mode=b[-1]
duplicate=uv.copy()
duplicate[-1]=duplicate[0]
for row in [(seed,.8,uv,mask,mode),(0,f,uv,mask,mode),(seed,f,duplicate,mask,mode),
            (seed,f,uv,0,mode),(seed,f,uv,mask,'reference')]:
    reject(validate,a,b[:-1]+[row])
reject(validate,a[:-1]+[a[0]],b)
model=ice.load_model()
values=np.array([independent(uv,i,model) for i,uv in enumerate(points,100)])
text=(HERE/'results.txt').read_text()
assert text.count('0.0492933')==1
reject(verify,values,text.replace('0.0492933','0.0492934').splitlines())
with redirect_stdout(StringIO()) as buf:
    main()
assert buf.getvalue()==(HERE/'calibration-audit.txt').read_text()

# Errors of opposite sign at two sites cancel if averaged too early.
# A constant offset at the third contributes to level error only.
import check
from unittest.mock import patch
sites=np.array([[.2,.6],[.6,.2],[.8,.7]])
def fixture(points,state,phase,gate,net,mode):
    np.testing.assert_array_equal(points,sites)
    assert phase==101 and gate==1 and state in (.15,.45,.7,.95)
    q=np.tile([0.,0.,1.,.5],(3,1))
    if state==.15:
        q[:2,3]=[.25,.75]
    if state==.95:
        q[:2,3]=[.75,.25]
    if mode!='reference':
        q[2,3]+=.25
        if state==.95:
            q[:2,3]=[.25,.75]
    return q
with patch.object(check,'evaluate',fixture):
    observed=check.compare(sites,101,model)
np.testing.assert_array_equal(observed,np.tile([0.,2/12,1/3],(5,1)))
assert values[1,2,2]>values[1,1,2] and values[1,3,1]>values[1,1,1]
