"""Evaluate all clamped lamp intervals and check direct witnesses."""
import numpy as np
from lamp_events import sweep
from order_score import fit, ROOT


def score(u,o,r,alpha,expected):
    def coefficients(p):
        n = np.stack([p[:,:,1],p[:,:,0],r[:,:,1],r[:,:,0]],axis=-2)
        x,z = n[...,0],n[...,2]
        c,s = np.cos(alpha),np.sin(alpha)
        return (x*c+z*s).reshape(-1,4),(z*c-x*s).reshape(-1,4)
    low,t,avg,at = sweep(coefficients(u),coefficients(o))
    assert abs(avg-expected)<1e-12
    def direct(angle):
        a = angle-alpha.swapaxes(-1,-2)
        def response(p):
            y = np.maximum(0,p[...,0]*np.sin(a)+p[...,2]*np.cos(a))
            return y[:,:,1]-y[:,:,0]
        truth = response(r)
        return np.mean((response(u)-truth)**2-(response(o)-truth)**2)
    for x in [t,*np.linspace(-np.pi/2,np.pi/2,5)]:
        assert abs(at(x)-direct(x))<1e-12 and at(x)>=low-1e-12
    assert abs(direct(t)-low)<1e-12
    decision = 'positive' if low>1e-12 else 'reversal' if low< -1e-12 else 'unresolved'
    print(f'{low:.11e} {np.degrees(t):.7f} {avg:.11e} {decision}')


def run():
    archive = (ROOT/'memory/arc.txt').read_text().splitlines()[1:]
    states = fit.base.inputs()
    pos = np.stack([uv[:,0]-.5 for uv in fit.base.trial.pairs.coordinates()])
    for step in (2,10):
        y = states[step]
        w,z = fit.inputs(step)
        u,same = fit.forecast(w,z,y,'uniform',8)
        o,_ = fit.forecast(w,z,y,'ordered',8)
        ref = fit.material(y,'reference')
        for mode in ('reference','neural'):
            p,q = [fit.material(v,mode) for v in (u,o)]
            for bend in (90,0):
                for mask in (same,~same,np.ones(len(y),bool)):
                    row = archive.pop(0).split()
                    assert row[:4]==[str(step),mode,str(bend),str(mask.sum())]
                    alpha = np.radians(bend)*pos[np.flatnonzero(mask)%4,None,:,None]
                    print(*row[:4],end=' ')
                    score(p[mask],q[mask],ref[mask],alpha,float(row[6]))
    assert not archive


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('enable assertions')
    print('step material bend nights minimum angle mean decision')
    run()
