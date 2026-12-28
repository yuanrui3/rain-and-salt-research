"""Transfer one fixed row mismatch, changing only the synthetic material phase."""
from linkage_code import HERE,sha256,c,np,solve,accept,geometry,TIMES
from registration_trace import evaluate,groups
from registration_rank import EPS,gap

PLAN='883c0274b4632f99a59048dc2e581cc275bcea28609821970edee73c171c4098'
PHASES=(100,101,102,103)

from math import cos,sin,tanh,hypot,tau

# Preserve the original scalar target arithmetic used by contact/reference.py.
def surface(x, y, amount, phases):
    if amount == 0:
        return (0., 0., 1., .09)
    u, v = (2*x+17)/34, (2*y+13)/26
    height, dx, dy = 0., 0., 0.
    angles = []
    for (a, b, weight), phase in zip(c.ref.WAVES, phases, strict=True):
        angle = tau*(a*u+b*v)+phase
        angles.append(angle)
        height += weight*cos(angle)
        gradient = weight*sin(angle)/hypot(a, b)
        dx += a*gradient
        dy += b*gradient
    ridge = tanh(3.2*height + 1.8*amount - .9)
    scale = .65 + .73*(1-ridge*ridge)
    detail = .68*ridge + .22*cos(angles[2])*sin(angles[0])
    def residual(value):
        return amount * max(-1.5, min(1.5, value))
    nx, ny = .14*residual(dx*scale), .14*residual(dy*scale)
    length = hypot(nx, ny, 1.)
    rough = .09 + .42*amount + .16*residual(detail)
    return nx/length, ny/length, 1./length, min(1., max(.04, rough))


def surfaces(t,phase,table):
    states=np.stack([c.f.replay(False,v,t,4)[0] for v in (False,True)])
    vector=np.stack([c.f.evaluate(c.f.UV,z,phase,z>0,mode='reference') for z in states])
    angles=np.random.default_rng(phase).uniform(0.,tau,4)
    reference=np.array([[surface(x,y,z,angles) for (x,y),z in zip(c.ref.POINTS,row,strict=True)]
                        for row in states])
    c.close(reference,vector)
    neural=np.stack([c.f.evaluate(c.f.UV,z,phase,z>0,c.f.NET) for z in states])
    lookup=np.stack([c.trial.lookup(c.f.UV,z,phase,z>0,table) for z in states])
    return states,reference,neural,lookup

def terms(bins,error):
    result=[]
    for g in bins:
        diff=error[1,g][None,:,:]-error[0,g][:,None,:]
        a=np.linalg.norm(diff[:,:,:3],axis=-1)
        u=max(float(v).as_integer_ratio()[1] for v in a.flat)
        value=np.array([int(float(v)*u) for v in a.flat],object).reshape(a.shape)
        result.append((value[:,:,None],u))
    return result

def prepare_phase(phase,table):
    data={t:surfaces(t,phase,table) for t in c.TIMES}
    bins=groups(np.concatenate([z for z,_,_,_ in data.values()]))
    base=geometry(bins)
    check=base&accept(data[2][2][:,:,:2],8)
    costs={t:gap(terms(bins,a-y),terms(bins,b-y),0) for t,(_,y,b,a) in data.items()}
    return data,bins,base,check,costs

def status(x,y):
    if abs(x)<=EPS:
        return 'tie'
    return 'reverse' if abs(y)>EPS and x*y<0 else 'no'

def worst(bins,terms,mask,registered,verify=None):
    sign=1 if registered<=0 else -1
    peak,ids=solve(bins,[(a*sign,s) for a,s in terms],mask,verify)
    return sign*peak,ids

def fmt(v):
    return f'{float(v):.14e}'

if __name__=='__main__':
    assert __debug__ and sha256((HERE/'LinkagePhasePlan.md').read_bytes()).hexdigest()==PLAN
    order=list(map(int,(HERE/'linkage-swap.txt').read_text().splitlines()[-1].split()[-1].split(',')))
    table=c.trial.fit(*c.trial.training())
    print('phase time registered transferred reversal [free_gap reversal checked_gap reversal]')
    for phase in PHASES:
        _,bins,base,check,costs=prepare_phase(phase,table)
        assert base[np.arange(221),order].all()
        wins=0
        for t,matrix in costs.items():
            registered=evaluate(bins,matrix,np.arange(221))
            transferred=evaluate(bins,matrix,order)
            outcome=status(registered,transferred)
            line=[phase,t,fmt(registered),fmt(transferred),outcome]
            if t in TIMES:
                wins+=int(outcome=='reverse')
                for mask in (base,check):
                    value,_=worst(bins,matrix,mask,registered)
                    line.extend((fmt(value),status(registered,value)))
            print(*line)
        print('summary',phase,int(wins==3),sum(not check[i,j] for i,j in enumerate(order)),
              base.sum()-221,check.sum()-221)
