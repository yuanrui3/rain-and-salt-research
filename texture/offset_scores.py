"""Two-second replay at all block origins, with fixed-site and moving-site controls."""
from pathlib import Path
import numpy as np
from origins import methods, OFFSETS
from registered import UV, from_keys
from replay import PHASES, close, contrast, reference, evaluate, branch, other_loss, EPS
from measure import project
from branch_loss import decompose, reversal

ROOT = Path(__file__).parent
NAMES = ('full','offset','uncompressed')
LAYOUTS = ('sites','blocks')


def normals(levels,phase,u,v):
    uv = UV+[u/128,v/128]
    check = np.array([((i+u+.5)/128,(j+v+.5)/128)
                      for j in range(8,128,16) for i in range(8,128,16)])
    np.testing.assert_array_equal(uv,check)
    y = evaluate(np.tile(uv,(levels.size,1)),np.repeat(levels.ravel(),64),phase,1.,
                 mode='reference').reshape(-1,64,4)
    phi = np.random.default_rng(phase).uniform(0.,2*np.pi,4)
    for k in [0,len(y)//2,len(y)-1]:
        for site in [0,7,8,27,63]:
            close(y[k,site],contrast.reference(check[site],levels.ravel()[k],phi))
    return y[...,:3]


def score(x,f,truth):
    estimate,_,disk,clamp = project(from_keys(x,f))
    got = decompose(branch(estimate),branch(truth))
    close(got,other_loss(estimate,truth))
    return got,(disk,clamp)


def old_rows():
    rows = {}
    for line in (ROOT/'replay.txt').read_text().splitlines():
        a = line.split()
        if a[:2]==['2','normal'] and a[2].isdigit() and a[3] in NAMES:
            rows[int(a[2]),a[3]] = list(map(float,a[4:]))
    assert len(rows)==24
    return rows


def collect():
    f = contrast.inputs()[2]
    assert f.shape==(512,2,2)
    old = old_rows()
    scores = np.full((2,16,8,3,3),np.nan)
    repairs = np.zeros((2,16,8,3,2),dtype=int)
    for idx,phase in enumerate(PHASES):
        tile = reference(phase)[::2][...,[0,1,3]]
        fields = methods(tile)
        base = normals(f,phase,0,0)
        for j,(u,v) in enumerate(OFFSETS):
            y = normals(f,phase,u,v)
            for k,name in enumerate(NAMES):
                for g,truth in enumerate([base,y]):
                    vals,count = score(fields[name][g,j],f,truth)
                    scores[g,j,idx,k] = vals
                    repairs[g,j,idx,k] = count
                    if j==0:
                        close(vals,old[phase,name])
    assert np.isfinite(scores).all()
    close(scores[0,0],scores[1,0])
    close(scores[0,:,:,2],np.broadcast_to(scores[0,0,:,2],(16,8,3)))
    return scores,repairs


def summarize(v):
    assert v.shape==(8,3,3)
    full,basis,raw = v.transpose(1,0,2)
    count,passes = reversal(basis,full)
    delta = basis-full
    higher = int(np.sum(delta[:,0]>EPS))
    lower = int(np.sum(delta[:,1]<-EPS))
    return delta,(higher,lower,count,int(passes))


def fmt(vals):
    return ' '.join(f'{x:.15e}' for x in vals)


def render(scores,repairs):
    print('fixed column row tile delta_E delta_I delta_C')
    for name,grid,checks in zip(LAYOUTS,scores,repairs,strict=True):
        votes = []
        cases = list(zip(OFFSETS,grid))+[(('all','all'),grid.mean(axis=0))]
        for (u,v),values in cases:
            delta,stats = summarize(values)
            for phase,row in zip(PHASES,delta,strict=True):
                print(name,u,v,phase,fmt(row))
            print(name,u,v,'mean',fmt(delta.mean(0)))
            print('decision',name,u,v,*stats)
            if u!='all':
                votes.append(stats)
        counts = np.array(votes)
        print('range',name,*counts[:,:3].min(0),*counts[:,:3].max(0),counts[:,3].sum())
        print('repairs',name,*checks.sum(axis=(0,1,2)))


if __name__=='__main__':
    render(*collect())
