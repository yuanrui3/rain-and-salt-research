"""Local model fitting and recurrent predictions. No route or outcome inputs."""
from dataclasses import dataclass
from math import exp, isfinite, tanh
import numpy as np

CAP = 59.4
R = exp(-1/48)
S = exp(-1/840)
METHODS = ('held','uncapped','smooth','hinge','analytical')


@dataclass(frozen=True)
class State:
    x: float
    g: float
    runoff: float = 0.
    release: float = 0.

    def accounts(self):
        return self.x,self.g,self.runoff,self.release


@dataclass(frozen=True)
class Step:
    state: State
    admitted: float
    before: float
    clipped: float


def basis(name,d):
    if name=='hinge':
        return (max(0.,d),)
    assert name=='smooth'
    z=d/10
    return (1.,z,*(tanh(2*(z-j)) for j in (-5,-4,-3,-2,-1,-.5,0,.5,1)))


def fit():
    inputs=[x+min(p,10)-CAP for x in (0,6,12,18,24,30,36,42,48,52,55,58)
            for p in (0,1,3,6,9,10,14)]
    result={}
    for name in ('smooth','hinge'):
        design=np.array([basis(name,d) for d in inputs],dtype=np.float64)
        target=np.maximum(0.,inputs)
        w,_,rank,_=np.linalg.lstsq(design,target,rcond=1e-12)
        assert np.isfinite(w).all()
        result[name]=tuple(map(float,w))
        print('fit',name,'columns',len(w),'rank',rank)
    return result


def one(model,weights,old,p):
    assert model in METHODS and isfinite(p) and p>=0
    if model=='held':
        return Step(old,0.,old.x,0.)
    v=min(10.,p)
    d=old.x+v-CAP
    if model=='analytical':
        raw=max(0.,d)
    elif model=='uncapped':
        raw=0.
    else:
        features=basis(model,d)
        assert len(weights[model])==len(features)
        raw=sum(a*b for a,b in zip(weights[model],features))
    assert isfinite(raw)
    rejected=min(v,max(0.,raw))
    admitted=v-rejected
    pool=old.x+admitted
    ground=old.g+(1-R)*pool
    state=State(R*pool,S*ground,old.runoff+(p-v)+rejected,old.release+(1-S)*ground)
    assert all(map(isfinite,state.accounts()))
    return Step(state,admitted,pool,abs(rejected-raw))


def predict(model,weights,initial,depths):
    current=initial
    steps=[]
    for p in depths:
        step=one(model,weights,current,p)
        steps.append(step)
        current=step.state
    return tuple(steps)
