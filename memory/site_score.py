"""Spatially varying local projection axes on registered sites."""
from math import asin, degrees, floor
import numpy as np
from order_score import ROOT, fit
from directional import moment

EPS = 1e-12


def evaluate(u,o,mask,archive):
    counts = np.bincount(np.flatnonzero(mask)%4,minlength=4)
    n = mask.sum()
    assert counts.sum()==n
    pooled = np.zeros((3,3))
    totals = np.zeros(5)
    negative = 0
    for j,count in enumerate(counts):
        if not count:
            continue
        idx = mask & (np.arange(len(mask))%4==j)
        x,y = u[idx],o[idx]
        def products(e):
            return np.einsum('nksi,nksj->sij',e,e)/(2*count)
        d = products(x)-products(y)
        val,axis = np.linalg.eigh(d)
        mean = d.mean(axis=0)
        a,v = np.linalg.eigh(mean)
        pooled += mean*count/n
        negative += int((val[:,0]<-EPS).sum())
        def project(q):
            return np.mean(np.sum(x*q,axis=-1)**2-np.sum(y*q,axis=-1)**2)
        totals += np.array([val[:,0].mean(),a[0],np.ptp(val,axis=1).mean(),
                            project(axis[:,:,0]),project(v[:,0])])*count/n
    g,f,r,pg,pf = totals
    np.testing.assert_allclose([pg,pf],[g,f],rtol=0,atol=EPS)
    np.testing.assert_allclose(pooled,moment(u[mask])-moment(o[mask]),rtol=0,atol=EPS)
    eig = np.linalg.eigvalsh(pooled)
    np.testing.assert_allclose(eig,archive,rtol=0,atol=EPS)
    c = eig[0]
    assert c>EPS and g<=f+EPS and f<=c+EPS
    angle = 90 if g>EPS or r==0 else degrees(asin(min(1,(c-EPS)/r)))
    print(n,*counts,*[f'{a:.12e}' for a in (g,f,c,r)],negative,floor(angle*1000)/1000)


def run():
    saved = (ROOT/'memory/directional.txt').read_text().splitlines()[1:]
    states = fit.base.inputs()
    for step in (2,10):
        y = states[step]
        w,z = fit.inputs(step)
        u,mask = fit.forecast(w,z,y,'uniform',8)
        o,_ = fit.forecast(w,z,y,'ordered',8)
        target = fit.response(fit.material(y,'reference')[...,:3])
        for mode in ('reference','neural'):
            x,b = [fit.response(fit.material(p,mode)[...,:3])-target for p in (u,o)]
            for group in (mask,~mask,np.ones(512,bool)):
                row, = [s.split() for s in saved if s.split()[:3]==[str(step),mode,str(group.sum())]]
                print(step,mode,end=' ')
                evaluate(x,b,group,list(map(float,row[3:6])))


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('enable assertions')
    print('step mode nights n0 n1 n2 n3 site surface common range negative degrees')
    run()
