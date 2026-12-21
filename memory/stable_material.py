"""Action-response floors on the fixed analytic material."""
from pathlib import Path
import math
import sys
import numpy as np
from stable import solve
from stable_audit import audit
from stable_score import load,ROOT

sys.path.insert(0,str(ROOT/'interaction'))
import contrast


def site_means(f):
    surface = contrast.trial.pairs.surface(f,np.arange(len(f)),'reference',None)
    half = contrast.error(contrast.interaction(surface))/2
    for x in (surface[:,::-1],surface[:,:,::-1]):
        np.testing.assert_allclose(contrast.error(contrast.interaction(x))/2,half,
                                   rtol=0,atol=1e-14)
    return half


def independent(f):
    rng = np.random.default_rng(8261)
    uv = [[((i+rng.random())/8,(j+rng.random())/8)
           for i in range(8) for j in range(8)] for _ in range(4)]
    phases = [np.random.default_rng(i).uniform(0.,math.tau,4) for i in range(100,104)]
    def measure(i,values):
        rough,normal = [],[]
        for point in uv[i%4]:
            samples = [contrast.reference(point,float(x),phases[i%4]) for x in values]
            diff = [math.fsum([a,-b,-c,d]) for a,b,c,d in zip(*samples,strict=True)]
            rough.append(abs(diff[3]))
            normal.append(math.hypot(*diff[:3]))
        return math.fsum(rough)/128,math.fsum(normal)/128
    return np.array([measure(i,row.ravel()) for i,row in enumerate(f)])


def summarize(rows,direct,forced):
    f = np.asarray(rows,dtype=float)
    scores = site_means(f)
    np.testing.assert_allclose(scores,independent(f),atol=1e-12,rtol=0)
    def mean(group):
        return scores[sorted(group)].sum(axis=0)/len(f)
    output = [mean(indices) for indices in (direct,forced-direct,forced)]
    np.testing.assert_allclose(output[0]+output[1],output[2],rtol=0,atol=1e-14)
    return mean,output


def report(root):
    nights,endpoints = load(root,512)
    sizes,direct,forced,cuts = solve(nights)
    assert (sizes,direct,forced,len(cuts))==audit(nights)
    archive = [r.split() for r in (root/'memory/results.txt').read_text().splitlines()]
    for j,rows in enumerate(endpoints):
        step = (2,10)[j]
        mean,output = summarize(rows,direct,forced)
        for depth in (0,8):
            code = lambda x:min((1<<depth)-1,int(x*(1<<depth)))
            group = {i for i,(a,b) in enumerate(nights) if code(a[j])==code(b[j])}
            prior, = [r for r in archive if r[:2]==[str(step),str(depth)]]
            assert int(prior[2])==len(group)
            np.testing.assert_allclose(mean(group),list(map(float,prior[5:7])),
                                       atol=5.01e-11,rtol=0)
        for name,result in zip(('direct','chain','forced'),output,strict=True):
            yield f'{step} {name} {result[0]:.10f} {result[1]:.10f}'


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    print('step group roughness normal')
    print(*report(ROOT),sep='\n')
