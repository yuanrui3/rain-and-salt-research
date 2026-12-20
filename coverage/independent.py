"""Independent coverage, masked material and scalar checks on every pair."""
from math import cos, floor, fsum, hypot, sin, sqrt, tau
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def close(a,b,epsilon=1e-10):
    np.testing.assert_allclose(a,b,atol=epsilon,rtol=0,equal_nan=False)


def inputs(state):
    def clamp(t):
        u = min(1.,max(0.,t))
        return 3*u**2 - 2*u**3
    def pack(heat,rime):
        depth = max(0.,-float(heat))
        c = floor(.5+255*clamp(depth/1.25))
        f = floor(.5+255*.85*float(rime)*clamp(depth/1.6))
        return c,f,clamp((c/255-.04)/.9)
    return np.asarray([[pack(*q) for q in row] for row in state]).transpose(2,0,1)


def shader(f,m,mode):
    from ice import load_model
    waves = [(3.1,1.7),(-1.9,5.7),(7.9,-2.3),(6.4,8.2)]
    phase = np.random.default_rng(100).random(4)*tau
    # Rebuild features in explicit site order. Conditioning depends on f alone.
    angles = [[tau*(a*i+b*j)/8+p for (a,b),p in zip(waves,phase,strict=True)]
              for i in (1,3,5,7) for j in (1,3,5,7)]
    sc = np.array([[sin(x) for x in row]+[cos(x) for x in row] for row in angles])
    x = np.empty((164,4,16,9))
    x[...,:8] = sc
    x[...,8] = 2*f[...,None]-1
    if mode=='neural':
        net = load_model()
        for k in ('1','2','3'):
            x = np.einsum('...i,ij->...j',x,net['w'+k])+net['b'+k]
            if k!='3':
                x = np.tanh(x)
        raw = x
    else:
        weights = [.44,-.32,.18,.26]
        terms = sc[:,4:]*weights
        ridge = np.tanh(3.2*terms.sum(1)+.9*x[...,8])
        rough = .68*ridge+.22*sc[:,6]*sc[:,0]
        def component(i):
            vec = [w*ab[i]/hypot(*ab) for ab,w in zip(waves,weights,strict=True)]
            return (sc[:,:4]*vec).sum(1)*(.65+.73*(1-ridge**2))
        raw = np.stack((component(0),component(1),rough),axis=-1)
    scale = (f*m)[...,None]
    u,v,r = np.moveaxis(np.clip(raw,-1.5,1.5),-1,0)
    u,v = .14*u*scale,.14*v*scale
    z = 1/np.sqrt(1+u*u+v*v)
    rough = np.clip(.09+scale*(.42+.16*r),.04,1.)
    return np.stack((u*z,v*z,z,rough),axis=-1)


def manual(pred,target):
    # Direct sitewise differences. Subtract schedules before weather order.
    d,err,endpoint = [],[],[]
    assert pred.shape == target.shape and pred.shape[:3]==(164,4,16)
    for p,t in zip(pred,target,strict=True):
        for values,anchors in zip(zip(*p),zip(*t),strict=True):
            a,b,c,e = values
            u,v,lu,lv = anchors
            assert np.array_equal(u,lu) and np.array_equal(v,lv)
            d.append((c-a)-(e-b))
            err.extend((hypot(*((a-b)-(u-v))),hypot(*((c-e)-(u-v)))))
            endpoint.extend(hypot(*(x-y)) for x,y in zip(values,anchors,strict=True))
    assert len(d)==164*16
    mean_square = fsum(hypot(*x)**2 for x in d)/len(d)
    return (sqrt(mean_square),fsum(err)/len(err),fsum(endpoint)/len(endpoint)),d


def verify(data,report):
    ref,rc,target,cases = data
    c0,f0,g0 = inputs(ref)
    assert np.array_equal(rc,c0)
    assert np.array_equal(ref[:,:2],ref[:,2:])
    close(target,shader(f0/255,g0,'analytic'))
    source = (ROOT/'penalties/weather.txt').read_text().splitlines()
    archive = {tuple(row[:3]):list(map(float,row[3:])) for row in map(str.split,source)
               if row[0] in ('errors','modes') and row[1]!='method'}
    expected = {}
    for arm in ('main','both','coarse'):
        q,pc,f,images = cases[arm]
        code,frost,g1 = inputs(q)
        assert np.array_equal(code,pc) and np.array_equal(frost/255,f)
        expected['counts',arm] = (
            sum(x!=y for x,y in zip(code.flat,c0.flat)),
            sum(x!=y for x,y in zip(g1.flat,g0.flat)),
            sum(x>0 and y==0 for x,y in zip(g1.flat,g0.flat)),
            sum(x==0 and y>0 for x,y in zip(g1.flat,g0.flat)),
            sum(row[i]!=row[i+2] for row in g1 for i in (0,1)))
        for mode in ('neural','analytic'):
            drift = {}
            for name,gate in (('reference',g0),('predicted',g1)):
                rendered,provided = images[mode,name]
                close(provided,gate,1e-12)
                field = shader(frost/255,gate,mode)
                close(rendered,field)
                for channel,sl,j in [('normal',slice(0,3),6),('rough',slice(3,4),4)]:
                    metrics,d = manual(field[...,sl],target[...,sl])
                    expected['score',arm,mode,channel,name] = metrics
                    drift[channel,name] = d
                    if mode=='neural' and name=='reference':
                        archived = archive['errors',arm,'average']
                        close(metrics,(archive['modes',arm,channel][-1],
                                       archived[j+1],archived[j]),1e-9)
            for channel in ('rough','normal'):
                r,p = [drift[channel,key] for key in ('reference','predicted')]
                square = fsum(hypot(*(a-b))**2 for a,b in zip(p,r,strict=True))/len(p)
                mixed = 2*fsum(float(a)*(float(b)-float(a)) for x,y in zip(r,p,strict=True)
                               for a,b in zip(x,y,strict=True))/len(r)
                delta = fsum(hypot(*a)**2-hypot(*b)**2 for a,b in zip(p,r,strict=True))/len(p)
                close(square+mixed,delta)
                expected['terms',arm,mode,channel] = (square,mixed)
    for mode in ('neural','analytic'):
        for channel in ('normal','rough'):
            effect = []
            for source in ('reference','predicted'):
                hi,lo = [expected['score',a,mode,channel,source][0] for a in ('both','main')]
                diff = hi-lo
                label = 'tie' if abs(diff)<=1e-9 else ('increase' if diff>0 else 'reverse')
                expected['change',mode,channel,source,label] = (diff,)
                effect.append(hi**2-lo**2)
            terms = np.subtract(expected['terms','both',mode,channel],
                                expected['terms','main',mode,channel])
            close(terms.sum(),effect[1]-effect[0])
            expected['difference',mode,channel] = terms
    assert expected.keys()==report.keys()
    for key,value in expected.items():
        if key[0]=='counts':
            assert report[key]==value
        else:
            close(report[key],value)
