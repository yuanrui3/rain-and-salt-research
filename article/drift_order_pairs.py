"""Storage only, after the original neural material evaluation."""
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0,str(ROOT/'observations'))
from cross_clock_study import dependencies

PLAN = 'c150e0c3bcb8a130df49481ba28ffad9c78dc1dbfae3ec010715c83d8ec040c9'
ARMS = ('main','both')
TOL = 1e-9


def get_fields(with_keys=False):
    # Reconstruct the existing cross-fit once through its published audit.
    # It verifies the training report before exposing the material inputs.
    pack = dependencies()
    audit = pack.audit
    trace = audit.record()
    audit.check(trace,audit.fixture())
    scores,images = trace[2:]
    fields,keys = {},{}
    for (name,q,ref,_),entry in zip(scores,images[1:],strict=True):
        if name in ARMS:
            packed,_ = pack.channels(q,entry)
            assert packed.shape==(164,4,16,4)
            fields[name] = packed
            gate = entry[3].reshape(164,4,16)[:,:,0]
            frost = audit.SURFACE.packed(q)[...,2]
            keys[name] = [[(float(g),int(f) if g else 0) for g,f in zip(gs,fs,strict=True)]
                          for gs,fs in zip(gate,frost,strict=True)]
    assert set(fields)==set(ARMS)
    coverage = images[0][3].reshape(164,2,16)
    support = np.count_nonzero(coverage[:,:,0]>0,axis=1)
    assert list(np.bincount(support))==[63,17,84]
    result = [fields[a] for a in ARMS],support
    if with_keys:
        return (*result,[keys[a] for a in ARMS])
    return result


def classify(x):
    return np.where(x>TOL,1,np.where(x< -TOL,-1,0))


def rms(x):
    return np.sqrt(np.mean(np.sum(x*x,axis=-1),axis=-1))


def drift(x):
    return rms((x[:,2]-x[:,3])-(x[:,0]-x[:,1]))


def channel(x,name):
    return x[:,:,:,3:] if name=='rough' else x[:,:,:,:3]


def store(x,width,name):
    y = x.astype({64:np.float64,32:np.float32,16:np.float16}[width]).astype(np.float64)
    if name=='unit':
        size = np.linalg.norm(y,axis=-1,keepdims=True)
        assert size.min()>0
        y /= size
    return y


def calculations(fields,support):
    for width in (64,32,16):
        for name in ('rough','normal') if width==64 else ('rough','normal','unit'):
            x = [channel(a,name) for a in fields]
            y = [store(a,width,name) for a in x]
            prior = np.array([drift(a) for a in x])
            now = np.array([drift(a) for a in y])
            assert np.all(now[:,support==0]==0)
            bounds = np.array([rms(b-a).sum(axis=1) for a,b in zip(x,y,strict=True)])
            assert np.all(abs(now-prior)<=bounds+1e-15)
            diff = prior[1]-prior[0]
            old = classify(diff)
            new = classify(now[1]-now[0])
            safe = abs(abs(diff)-TOL)>bounds.sum(axis=0)+1e-15
            assert np.all(old[safe]==new[safe])
            counts = np.bincount((old+1)*3+new+1,minlength=9)
            pooled = np.sqrt(np.mean(now**2,axis=1))
            base = np.sqrt(np.mean(prior**2,axis=1))
            change = int(classify(pooled[1]-pooled[0])!=classify(base[1]-base[0]))
            yield width,name,now,pooled,bounds,safe,counts,change


def main():
    assert __debug__ and sha256((HERE/'DriftOrderPairsPlan.md').read_bytes()).hexdigest()==PLAN
    fields,support = get_fields()
    table = (ROOT/'penalties/weather.txt').read_text().splitlines()
    archive = {(r[1],r[2]):r[-1] for r in map(str.split,table) if r[0]=='modes'}
    print('pairs 164 sites 16 active_both 84 active_one 17 inactive 63')
    print('bits output n main both gap changed certified LL LT LH TL TT TH HL HT HH')
    for width,name,now,pooled,bounds,safe,counts,change in calculations(fields,support):
        if width==64:
            for arm,x in zip(ARMS,pooled,strict=True):
                assert f'{x:.11f}'==archive[arm,name]
        print(width,name,len(support),*(f'{x:.12e}' for x in (*pooled,pooled[1]-pooled[0])),
              change,int(safe.sum()),*counts)


if __name__=='__main__':
    main()
