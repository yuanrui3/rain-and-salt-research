"""Primal and dual checks for the last one-coefficient-per-storm case."""
import numpy as np
from storm_normals import cases,archive,shape,per_pair,mix,verify
from storm_support import tests,game,response


def fields(p,t):
    delta=p-t
    all_errors=np.stack([*delta,delta[0]-delta[1]])
    return np.concatenate([np.pad(all_errors[...,3:],((0,0),(0,0),(0,0),(0,2))),
                           all_errors[...,:3]])


def inputs():
    limits=archive()[0]
    goals=np.r_[limits['rough'],limits['normal']]
    (_,a,b,c),=cases([(18027,2,'main')])
    u,v,t=map(shape,[a,b,c])
    sag=np.maximum(0.,1.-np.linalg.norm((u[...,:3]+v[...,:3])/2,axis=-1)).mean((1,2))
    return u,v,t,goals,np.r_[0.,0.,0.,sag,sum(sag)]


def main():
    tests()
    u,v,t,goals,sag=inputs()
    x,y=fields(u,t),fields(v,t)
    strategies=[]
    payoffs=[]
    q=np.ones(6)/6
    lower=-np.inf
    upper=np.inf
    for step in range(1,81):
        z,loss,minimum,_=response(x,y,q)
        bound=minimum-q @ (goals+sag)
        if bound>lower:
            lower=bound
            support=q.copy()
        strategies.append(z)
        payoffs.append(loss-goals)
        distribution,q=game(payoffs)
        w=distribution @ np.stack(strategies)
        actual=per_pair(mix(u,v,w),t).mean(1)
        current=max(actual-goals)
        if current<upper:
            upper=current
            coeff=w.copy()
            scores=actual.copy()
        assert lower<=upper+1e-13
        if lower>1e-11 or upper< -1e-11:
            break
    verify(u,v,t,coeff,scores)
    status='pass' if upper< -1e-11 else 'excluded' if lower>1e-11 else 'unresolved'
    print(status,step)
    for name,row in [('bounds',[lower,upper]),('support',support),('scores',scores),
                     ('sagitta',sag),('coefficients',coeff)]:
        print(name,*(f'{x:.17g}' for x in row))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main()
