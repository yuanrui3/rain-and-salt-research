"""Run only after the numerical protocol has been published."""
import numpy as np
from bound import prior, arrivals, classify
from chord_score import coefficients
from radius import curve, search, EPS


def original(states,ids):
    rough = prior.trial.pairs.surface(states,ids,'reference',None)[...,3]
    return (states[:,:,1]-states[:,:,0],rough[:,:,1]-rough[:,:,0])


def distance(x,y):
    return np.sqrt(x*x+np.mean(y*y,axis=-1))


def run(step,states):
    same,_ = classify(arrivals(step),8)
    ids = np.flatnonzero(same)
    assert len(ids)==121
    curves = [curve(*coefficients(uv,100+j))
              for j,uv in enumerate(prior.trial.pairs.coordinates())]
    results = [search(curves[i%4],*states[i]) for i in ids]
    base,low,high,count,points = map(np.asarray,zip(*results))
    assert np.all((points>=0)&(points<=1))
    assert np.all((low>=0)&(low<=high))
    assert np.all((count==4096)|(high-low<=1e-5+1e-14))
    x,y = original(states[ids],ids)
    xx,yy = original(np.repeat(points[:,None,:],2,axis=1),ids)
    direct = distance(x[:,0]-x[:,1],y[:,0]-y[:,1])/2
    worst = distance(x-xx,y-yy).max(axis=1)
    np.testing.assert_allclose(direct,base,rtol=0,atol=1e-10)
    np.testing.assert_allclose(worst,base+high-EPS,rtol=0,atol=1e-10)
    for night,(b,l,h,n,(u,v)) in zip(ids,results,strict=True):
        print(step,night,format(b,'.17g'),format(l,'.17g'),format(h,'.17g'),
              n,format(u,'.17g'),format(v,'.17g'))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('enable assertions')
    inputs = prior.inputs()
    print('step night baseline lower_excess upper_excess splits parked idle')
    for step in (2,10):
        run(step,inputs[step])
