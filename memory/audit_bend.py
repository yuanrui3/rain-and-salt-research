"""Recover sampled minima by trigonometric entries and Sylvester's test."""
import numpy as np
from order_score import ROOT, fit


def check(x,y,ids,row):
    angles = np.arange(-256,257)*np.pi/256
    pos = np.concatenate([uv[:,0]-.5 for uv in fit.base.trial.pairs.coordinates()])
    phase = np.outer(angles,pos)
    c,s = np.cos(phase),np.sin(phase)
    def component(i,j):
        gain = x[...,i]*x[...,j]-y[...,i]*y[...,j]
        return np.concatenate([gain[ids%4==k].sum((0,1)) for k in range(4)])/(128*len(ids))
    a,b,h,d,e,f = [component(i,j) for i in range(3) for j in range(i,3)]
    xx = (c*c*a+2*c*s*h+s*s*f).sum(1)
    zz = (a+f).sum()-xx
    xz = ((c*c-s*s)*h+c*s*(f-a)).sum(1)
    xy = c @ b+s @ e
    yz = c @ e-s @ b
    def positive(t):
        u,v,w = xx-t,d.sum()-t,zz-t
        minor = u*v-xy**2
        det = minor*w+2*xy*xz*yz-u*yz**2-v*xz**2
        return (u>0)&(minor>0)&(det>0)
    angle,flat,allow,lo,hi = map(float,row[3:])
    assert positive(hi-2e-14).all()
    assert np.flatnonzero(~positive(hi)).tolist()==[int(angle*256/180)+256]
    assert positive(flat-1e-14)[256] and not positive(flat+1e-14)[256]
    assert lo>1e-12 and abs(hi-lo-allow-2e-14)<2e-18
    # The eigenvalue range is at most sqrt(2) times the Frobenius norm.
    norm = np.sqrt(a*a+d*d+f*f+2*(b*b+h*h+e*e))
    cap = np.sqrt(2)*np.sum(pos**2*norm)*(np.pi/256)**2/4
    assert allow<=cap+1e-18 and hi-2e-14-cap>1e-12


def run():
    rows = (ROOT/'memory/bend.txt').read_text().splitlines()[1:]
    states = fit.base.inputs()
    for step in (2,10):
        w,z = fit.inputs(step)
        y = states[step]
        pred = [fit.forecast(w,z,y,m,8)[0] for m in ('uniform','ordered')]
        codes = np.minimum(255,np.floor(z*256))
        same = codes[:,0]==codes[:,1]
        ref = fit.material(y,'reference')[...,:3]
        for mode in ('reference','neural'):
            errors = [np.diff(fit.material(p,mode)[...,:3]-ref,axis=2).squeeze(2) for p in pred]
            for mask in (same,~same,np.ones(512,bool)):
                ids = np.flatnonzero(mask)
                row = rows.pop(0).split()
                assert row[:3]==[str(step),mode,str(len(ids))]
                check(errors[0][ids],errors[1][ids],ids,row)
    assert not rows


if __name__=='__main__':
    run()
    print('PASS 12 grid minima and flat controls without eigenvalue calls')
