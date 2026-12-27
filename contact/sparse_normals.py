"""Require roughness everywhere and optionally add normal triples at fixed sites."""
from contextlib import redirect_stdout
from io import StringIO
from itertools import combinations
import numpy as np
import phase_channels as pc
from hidden_phase import WEIGHTS,path


def mask(sites):
    return sum(1<<j for j in sites)


def subsets(sites):
    return [p for n in range(9) for p in combinations(sites,n)]


def inputs():
    with redirect_stdout(StringIO()):
        data = {s:q for s,_,q in pc.tables()}
        _,shift,joint = pc.census(data,[0,1,2,3])
    assert min(w.bit_count() for w in shift)==8 and joint<=shift
    panels = [p for p in combinations(range(16),8) if mask(p) in shift]
    assert len(panels)==144 and sum(mask(p) in joint for p in panels)==139
    codes = {(s,d):np.diff(q[16+d:22+d],axis=0)
             for s,q in data.items() for d in range(-16,17)}
    pairs = list(combinations(codes,2))
    delta = np.stack([codes[a]!=codes[b] for a,b in pairs])
    weights = 1<<np.arange(16)
    def intervals(values):
        return np.concatenate([values[:,i:i+3] for i in range(3)])
    r = intervals(delta[...,3]@weights)
    n = intervals(delta[...,:3].any(axis=3)@weights)
    rivals = np.tile([a[1]!=b[1] for a,b in pairs],3)
    return panels,codes,pairs,r,n,rivals


def solve(inputs):
    panels,codes,pairs,r,n,rivals = inputs
    answers = {}
    for sites in panels:
        rough = r & mask(sites)
        ids = np.flatnonzero((WEIGHTS[rough]<2).all(axis=1))
        opts = subsets(sites)
        extra = np.array([mask(p) for p in opts])
        failed = (WEIGHTS[rough[ids,None,:] | (n[ids,None,:]&extra[None,:,None])]<2).all(axis=2)
        answers[sites] = tuple({p for p,ok in zip(opts,~bad,strict=True) if ok}
                               for bad in (failed[rivals[ids]].any(axis=0),failed.any(axis=0)))
    return answers


def witness(inputs,sites,extra,k):
    panels,codes,pairs,r,n,rivals = inputs
    remain = extra[1:]
    bad = (WEIGHTS[(r&mask(sites))|(n&mask(remain))]<2).all(axis=1)
    idx = int(np.flatnonzero(bad if k else bad&rivals)[0])
    interval,j = divmod(idx,len(pairs))
    a,b = pairs[j]
    walk = path(interval-2)
    drops = []
    restored = []
    for z in walk:
        def read(key,i,selected):
            v = codes[key][z+2,i]
            return tuple(v) if i in selected else (v[3],)
        diff = [i for i in sites if read(a,i,remain)!=read(b,i,remain)]
        assert len(diff)<=1
        drops.append(diff[0] if diff else sites[0])
        for i in sites:
            if i!=drops[-1]:
                assert read(a,i,remain)==read(b,i,remain)
        if sum(read(a,i,extra)!=read(b,i,extra) for i in sites)>=2:
            restored.append(z)
    assert restored
    return a,b,walk,tuple(drops),tuple(restored)


def report(inputs,answers):
    for k,label in enumerate(('shift','joint')):
        choices = [(s,p) for s,sets in answers.items() for p in sets[k]]
        for j in range(9):
            winners = [s for s,p in choices if len(p)==j]
            print(label,j,len(winners),len(set(winners)))
        s,p = min(choices,key=lambda t:(len(t[1]),t))
        print(label,s,p,8+3*len(p))
        if p:
            print(label,witness(inputs,s,p,k))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    source = inputs()
    report(source,solve(source))
