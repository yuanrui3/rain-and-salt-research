"""Replay previously inspected training nights against the frozen material encodings."""
from pathlib import Path
import sys
import numpy as np
from branch_loss import decompose, reversal
from registered import UV, encode_set, predictions, take
from measure import PHASES, reference, evaluate
from storage import METHODS

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'interaction'))
import contrast

LABELS = (*METHODS,'uncompressed')
CHANNELS = {'normal':slice(None,3),'roughness':slice(3,4)}
EPS = 1e-12


def close(x,y):
    np.testing.assert_allclose(x,y,rtol=0.,atol=EPS,equal_nan=False)


def target(f,phase):
    uv = np.tile(UV,(f.size,1))
    levels = np.repeat(f.ravel(),len(UV))
    values = evaluate(uv,levels,phase,1.,mode='reference').reshape(f.size,len(UV),4)
    assert np.isfinite(values).all()
    return values


def second_target(f,phase):
    # Factor the spatial terms once per texel, then sweep all frost values.
    coords = np.array([[(2*x+1)/256,(2*y+1)/256]
                       for y in range(8,128,16) for x in range(8,128,16)])
    np.testing.assert_array_equal(UV,coords)
    wave = np.array([[3.1,1.7],[-1.9,5.7],[7.9,-2.3],[6.4,8.2]])
    weight = np.array([.44,-.32,.18,.26])
    phi = np.random.default_rng(phase).uniform(0.,2*np.pi,4)
    theta = 2*np.pi*(coords@wave.T)+phi
    slope = (np.sin(theta)*weight)@(wave/np.hypot(*wave.T)[:,None])
    h = np.cos(theta)@weight
    s = f.reshape(-1,1)
    ridge = np.tanh(3.2*h+1.8*s-.9)
    a = (.65+.73*(1-ridge**2))[...,None]*slope
    xy = .14*s[...,None]*np.clip(a,-1.5,1.5)
    normal = np.concatenate([xy,np.ones_like(xy[...,:1])],axis=-1)
    normal /= np.sqrt(np.sum(normal**2,axis=-1,keepdims=True))
    roughness = .68*ridge+.22*np.cos(theta[:,2])*np.sin(theta[:,0])
    rough = np.clip(.09+.42*s+.16*s*np.clip(roughness,-1.5,1.5),.04,1.)
    y = np.concatenate([normal,rough[...,None]],axis=-1)
    for i in [0,f.size//2,f.size-1]:
        for j in [0,7,8,63]:
            close(y[i,j],contrast.reference(coords[j],s[i,0],phi))
    return y


def other_loss(p,y):
    # Calculate squared losses before averaging over sites and nights.
    a,b,c,d = (p-y).reshape(-1,4,64,p.shape[-1]).transpose(1,0,2,3)
    terms = (a,b,c,d)
    e = sum((t**2).sum() for t in terms)/(4*a.shape[0]*64)
    i = np.mean(np.sum(((c-a)-(d-b))**2,axis=-1))
    # Positive pair products minus all products across the two signs.
    products = a*d+b*c-(a+d)*(b+c)
    cross = 2*np.mean(products.sum(-1))
    return np.array([e,i,cross])


def branch(x):
    return x.reshape(-1,4,64,x.shape[-1]).transpose(0,2,1,3)


def paired(pred,ref,other,ref2):
    vals = decompose(branch(pred),branch(ref))
    independent = other_loss(other,ref2)
    close(vals,independent)
    return vals,independent


def replay(inputs):
    scores,checks,repairs = {},{},{}
    for phase in PHASES:
        keys = reference(phase)[::2][...,[0,1,3]]
        independent = second_target(np.arange(16)/15,phase)
        close(take(keys),independent[...,[0,1,3]])
        meta,blobs = encode_set(phase,keys)
        for step in (2,10):
            f = inputs[step]
            assert f.shape==(512,2,2)
            close(contrast.interaction(f),f.reshape(-1,4)@np.array([-1,1,1,-1]))
            y = target(f,phase)
            y2 = second_target(f,phase)
            close(y,y2)
            for name,(pred,alt,counts) in predictions(phase,keys,meta,blobs,f):
                repairs[step,phase,name] = counts
                for kind,sl in CHANNELS.items():
                    key = step,kind,phase,name
                    scores[key],checks[key] = paired(pred[...,sl],y[...,sl],alt[...,sl],y2[...,sl])
    assert len(scores)==len(checks)==192 and len(repairs)==96
    return scores,checks,repairs


def classify(delta):
    return int(delta>EPS)-int(delta < -EPS)


def report(scores,checks,repairs):
    def fmt(v):
        return ' '.join(f'{x:.15e}' for x in v)

    print('step channel tile method E I C')
    for step in (2,10):
        for kind in CHANNELS:
            collected = {}
            for name in LABELS:
                ids = [(step,kind,i,name) for i in PHASES]
                matrix = np.stack([scores[k] for k in ids])
                collected[name] = matrix
                for phase,row in zip(PHASES,matrix):
                    print(step,kind,phase,name,fmt(row))
                print(step,kind,'mean',name,fmt(matrix.mean(0)))
            a,b = collected['offset'],collected['full']
            delta = a-b
            count,passes = reversal(a,b)
            other = np.stack([checks[step,kind,i,'offset']-checks[step,kind,i,'full']
                              for i in PHASES])
            close(delta,other)
            for name,x,y in zip([*PHASES,'mean'],[*delta,delta.mean(0)],[*other,other.mean(0)]):
                assert list(map(classify,x[:2]))==list(map(classify,y[:2]))
                print(step,kind,name,'difference',fmt(x))
            classes = [(classify(x),classify(y)) for x,y,_ in other]
            ec = sum(x==1 for x,y in classes)
            ic = sum(y==-1 for x,y in classes)
            assert classes.count((1,-1))==count
            pooled = tuple(map(classify,other.mean(0)[:2]))
            assert passes==(count>=7 and pooled==(1,-1))
            print('counts',step,kind,ec,ic,count,'reversal' if passes else 'no_reversal')
    print('step tile method outside_disk clamped_roughness')
    for k,v in sorted(repairs.items()):
        print(*k,*v)


if __name__=='__main__':
    report(*replay(contrast.inputs()))
