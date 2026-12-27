"""Compare event-specific refinements of the same 164 training pairs."""
from itertools import permutations
from math import fsum,comb
import sys
import numpy as np
import study
import summary
sys.path.insert(0,str(study.ROOT))
sys.path.insert(0,str(study.ROOT/'transition'))
from transition import rollout

BITS = (1,2,4,8)
EVENTS = 'PWDS'


def paths(z,e,f,c):
    nodes = {0:z}
    for j in range(3):
        children = {}
        for k,x in nodes.items():
            for bit in (0,1):
                y = rollout.advance(x,e[:,j],f if bit else c)
                children[k+(bit<<j)] = y
        nodes = children
    target = rollout.advance(nodes[7],e[:,3],f)
    result = {}
    for mask in range(16):
        # Prefix tree bits above represent positions, not event identities.
        early = mask&7
        reverse = (mask&1)+((mask&2)<<1)+((mask&4)>>1)
        start = nodes[early].copy()
        start[1::2] = nodes[reverse][1::2]
        dt = f if mask&8 else c
        cols = []
        for late in (False,True):
            a,b = e[:,3].copy(),e[:,3].copy()
            a[:,2] = 480
            b[:,2] -= 480
            if late:
                a,b = b,a
            cols.append(rollout.advance(rollout.advance(start,a,dt),b,dt))
        result[mask] = np.stack(cols)
        assert result[mask].shape==(2,328,2) and np.isfinite(result[mask]).all()
    for x in result[15]:
        np.testing.assert_allclose(x,target,rtol=0,atol=1e-10)
    return target,result


def allocate(loss):
    data = {bit:[] for bit in BITS}
    for order in permutations(BITS):
        old = 0
        for bit in order:
            data[bit].append(loss[old]-loss[old+bit])
            old += bit
    rows = []
    for bit in BITS:
        terms = data[bit]
        avg = fsum(terms)/24
        alternate = fsum((loss[k]-loss[k+bit])/(4*comb(3,k.bit_count()))
                         for k in range(16) if not k&bit)
        assert abs(avg-alternate)<1e-12
        rows.append((loss[0]-loss[bit],avg,min(terms),max(terms)))
    assert abs(fsum(row[1] for row in rows)-(loss[0]-loss[15]))<1e-12
    return rows


def run(oracle=None):
    z,e,_ = study.select(*rollout.generate('train'))
    lines = (study.ROOT/'inheritance/results.txt').read_text().splitlines()
    def contrast(state):
        h = np.maximum(0,-state[...,0])
        return h[...,::2]-h[...,1::2]
    for f,c in summary.SETTINGS:
        target,result = paths(z,e,f,c)
        if oracle:
            oracle(z,e,f,c,target,result)
        err = {m:np.mean(abs(contrast(y)-contrast(target)),axis=1) for m,y in result.items()}
        for name,m in dict(FF=15,FC=7,CF=8,CC=0).items():
            row, = [line.split() for line in lines if line.startswith(f'errors {f} {c} ice {name} ')]
            np.testing.assert_allclose(err[m],list(map(float,row[7:9])),atol=1e-9,rtol=0)
        loss = [float(err[i].mean()) for i in range(16)]
        print(f,c,'loss',*(f'{v:.12g}' for v in loss),flush=True)
        for event,row in zip(EVENTS,allocate(loss),strict=True):
            print(f,c,event,*(f'{v:.12g}' for v in row),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run()
