"""Compare three step caps on paired training histories."""
import sys
import numpy as np
import study
sys.path.insert(0,str(study.ROOT))
from shelter import check as surface
from transition import rollout
from cell import rates

POLICIES = ('base','uniform','selective')


def choose(h,a,hours):
    return np.where((h<=0)&(h+a*hours<=0),3600,1800)


def simulate(z,e,policy):
    histories = []
    active = padded = 0
    for late in (False,True):
        state = z.copy()
        a,b = e[:,3].copy(),e[:,3].copy()
        a[:,2] = 480
        b[:,2] -= 480
        logs = []
        for event in [*e[:,:3].transpose(1,0,2),*( (b,a) if late else (a,b) )]:
            caps = choose(state[:,0],rates(event)[0],event[:,2]/3600) if policy=='selective' else np.full(328,3600 if policy=='base' else 1800)
            ticks = np.ceil(event[:,2]/caps).astype(int)
            active += int(sum(ticks))
            padded += int(164*(max(ticks[::2])+max(ticks[1::2])))
            for cap in (1800,3600):
                ids = caps==cap
                if ids.any():
                    state[ids] = rollout.advance(state[ids],event[ids],cap)
            logs.append((state.copy(),caps))
        histories.append(logs)
    return histories,(active,padded)


def render(z,gate):
    ice = surface.mm(z)
    frost = surface.packed(z)[:,2]/255.
    mat = surface.material(frost,gate,'neural')
    return dict(ice=ice[:,None,None],rime=z[:,1,None,None],packed=frost[:,None,None],
                rough=mat[...,3:4],normal=mat[...,:3])


def loss(y,t):
    d = (y[::2]-y[1::2])-(t[::2]-t[1::2])
    return np.linalg.norm(d,axis=-1).mean()


def run(oracle=None):
    z,e,_ = study.select(*rollout.generate('train'))
    ref = z.copy()
    for event in e[:,:4].transpose(1,0,2):
        ref = rollout.advance(ref,event,10)
    gate = surface.smooth((surface.packed(ref)[:,0]/255.-.04)/.9)
    target = render(ref,gate)
    archive = (study.ROOT/'inheritance/results.txt').read_text().splitlines()
    stored = {}
    for policy in POLICIES:
        logs,cost = simulate(z,e,policy)
        fields = [render(seq[-1][0],gate) for seq in logs]
        scores = {k:[loss(d[k],t) for d in fields] for k,t in target.items()}
        if policy=='base':
            for k,x in scores.items():
                row, = [s.split() for s in archive if s.startswith(f'errors 10 3600 {k} CC ')]
                np.testing.assert_allclose(x,list(map(float,row[7:9])),atol=1e-9,rtol=0)
        if oracle:
            oracle(z,e,policy,logs,cost,target,fields,scores)
        stored[policy] = logs,cost,fields
        print(policy,*cost,*(f'{np.mean(x):.12g}' for x in scores.values()))
    a,b,c = (stored[p] for p in POLICIES)
    for j in range(2):
        assert c[1][j]<=b[1][j]<=2*a[1][j]
    heat = max(abs(u[0][:,0]-v[0][:,0]).max() for x,y in zip(b[0],c[0])
               for u,v in zip(x,y))
    changes = {}
    for k in target:
        changes[k] = np.stack([x[k]-y[k] for x,y in zip(b[2],c[2])])
    ice = changes['ice']
    contrast = abs(ice[:,::2]-ice[:,1::2]).max()
    print('heat thickness contrast',heat,abs(ice).max(),contrast)
    print('changed frost material',np.count_nonzero(changes['packed']),
          np.count_nonzero(np.any(abs(np.concatenate([changes['rough'],changes['normal']],axis=-1))>1e-12,axis=(2,3))))
    assert max(heat,abs(ice).max(),contrast)<=1e-10


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run()
