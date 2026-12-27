"""Check the roughness minimax value with independently scored coefficients."""
import numpy as np
from shared_order import cases,archive,close,surviving
from storm_game import tests,optimize


def errors(p,t):
    a,b=(p[...,3]-t[...,3]).reshape(2,164,16)
    return np.stack([a,b,a-b],axis=1)


def run():
    tests()
    limits=archive()[0]['rough']
    print('seed partition arm wet dry contrast lower upper support_wet support_dry support_contrast status')
    for key,u,v,t in cases(surviving()):
        low,high,w,s=optimize(errors(u,t),errors(v,t),limits)
        actual=(1-w[None,:,None])*u[...,3].reshape(2,164,16)+w[None,:,None]*v[...,3].reshape(2,164,16)
        ref=t[...,3].reshape(2,164,16)
        wet,dry=abs(actual-ref).mean((1,2))
        contrast=abs((actual[0]-actual[1])-(ref[0]-ref[1])).mean()
        scores=np.array([wet,dry,contrast])
        close(np.max(scores-limits),high,1e-13)
        if low>1e-11:
            status='excluded'
        elif high< -1e-11:
            status='rough_pass'
        else:
            status='unresolved'
        print(*key,*(f'{x:.15f}' for x in [*scores,low,high,*s]),status)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run()
