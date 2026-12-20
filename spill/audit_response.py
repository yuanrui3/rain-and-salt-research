"""Check all archived response rows with scalar samples and exact path contractions."""
from fractions import Fraction as F
from itertools import product
from math import sqrt
from pathlib import Path

from report_response import contract, load_model, sample

HERE = Path(__file__).resolve().parent


def close(token,value):
    assert abs(float(token)-value)<=1e-12*max(1,abs(value))


def probes(learned,step):
    uvs = (1,3,5,7)
    samples = {}
    for i,j,k in product(uvs,uvs,range(65)):
        uv = i/8,j/8
        h = k/64
        l = h-h*float(step)
        x = sample(learned,*uv,h)
        y = sample(learned,*uv,l)
        samples[(*uv,k)] = (abs(x[3]-y[3]),sqrt(sum((x[t]-y[t])**2 for t in range(3))))
    for ix in range(2):
        peak = max(v[ix] for v in samples.values())
        who = min(p for p,v in samples.items() if peak-v[ix]<=1e-12)
        yield peak,who


def audit(rows):
    it = iter(rows)
    bounds = contract(load_model())
    assert next(it)=='component absolute centered'
    for name,pair in zip('xyr',bounds,strict=True):
        label,absolute,centered = next(it).split()
        assert label==name
        close(absolute,float(pair[0]))
        close(centered,float(pair[1]))
    # Order is roughness then normal. Treat all constants as exact decimals.
    maximum = (F(33,50)**2,F(4*882,10882))
    rates = {'analytic':(F(75984,100000)**2,F(14,100)**2*F(291744,100000)**2)}
    for k,key in enumerate(('absolute','centered')):
        x,y,z = (row[k] for row in bounds)
        rates[key] = ((F(33,50)+F(4,25)*z)**2,
                      F(49,10000)*((3+2*x)**2+(3+2*y)**2))
    assert next(it)=='method d channel range raw capped informative probe u v j'
    votes = {method:set() for method in rates}
    for neural in (False,True):
        for den in (1024,64,8,2):
            step = F(1,den)
            for i,(peak,who) in enumerate(probes(neural,step)):
                channel = ('roughness','normal')[i]
                for key in (('absolute','centered') if neural else ('analytic',)):
                    m,d,c,limit,raw,cap,flag,obs,u,v,j = next(it).split()
                    assert (m,F(d),c)==(key,step,channel)
                    high = rates[key][i]/den**2
                    close(limit,sqrt(maximum[i]))
                    close(raw,sqrt(high))
                    close(cap,sqrt(min(high,maximum[i])))
                    assert int(flag)==int(high<maximum[i])
                    if high<maximum[i]:
                        votes[key].add(f'{step}-{channel}')
                    assert abs(float(obs)-peak)<=1e-12
                    assert (float(u),float(v),int(j))==who
                    assert peak<=min(sqrt(high),sqrt(maximum[i]))+1e-12
    for method,items in votes.items():
        assert next(it)==f'{method} informative {len(items)}'
    assert votes['absolute']<=votes['centered']
    diff = votes['centered']-votes['absolute']
    label,count,*switches = next(it).split()
    assert label=='switches' and int(count)==len(diff)==len(switches) and set(switches)==diff
    assert next(it,None) is None


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    audit((HERE/'response.txt').read_text().splitlines())
    print('Response limits, decisions, probes, witnesses and switches verified')
