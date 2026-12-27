"""Enumerate fixed extra scalar readings on eight-site roughness panels."""
from itertools import combinations,product
import numpy as np
import sparse_normals as sn


def prepare():
    source = sn.inputs()
    panels,codes,pairs,rough,normal,rivals = source
    triples = sn.solve(source)
    for k,total in enumerate((3,2)):
        assert sum(len(p)==2 for row in triples.values() for p in row[k])==total
    difference = np.stack([codes[a]!=codes[b] for a,b in pairs])
    masks = difference[...,:3].transpose(0,1,3,2)@(1<<np.arange(16))
    channels = np.concatenate([masks[:,j:j+3] for j in range(3)])
    assert np.array_equal(np.bitwise_or.reduce(channels,axis=-1),normal)
    return source,channels


def constraints(source,channels,sites):
    _,_,_,rough,_,rivals = source
    baseline = rough&sn.mask(sites)
    ids = np.flatnonzero((sn.WEIGHTS[baseline]<2).all(axis=1))
    effects = np.stack([channels[ids,:,j]&(1<<i)
                        for i,j in product(sites,range(3))])
    return baseline[ids],effects,rivals[ids]


def search(source,channels):
    info = {s:constraints(source,channels,s) for s in source[0]}
    answers = [[],[]]
    for n in range(7):
        choices = np.array(list(combinations(range(24),n)),dtype=int)
        found = [set(),set()]
        for sites,(base,effects,rivals) in info.items():
            labels = list(product(sites,'xyz'))
            for start in range(0,len(choices),512):
                chunk = choices[start:start+512]
                extra = np.bitwise_or.reduce(effects[chunk],axis=1)
                bad = (sn.WEIGHTS[base|extra]<2).all(axis=2)
                for k in range(2):
                    if answers[k] and answers[k][-1]:
                        continue
                    passes = ~(bad if k else bad[:,rivals]).any(axis=1)
                    for row in chunk[passes]:
                        found[k].add((sites,tuple(labels[i] for i in row)))
        for k in range(2):
            if len(answers[k])==n:
                answers[k].append(found[k])
        if all(rows[-1] for rows in answers):
            return answers
    raise AssertionError('Earlier upper bound lost')


def witness(source,channels,k,sites,extra):
    _,codes,pairs,rough,_,rivals = source
    masks = rough&sn.mask(sites)
    for i,c in extra[1:]:
        masks |= channels[:,:,'xyz'.index(c)]&(1<<i)
    fail = (sn.WEIGHTS[masks]<2).all(axis=1)
    interval,j = divmod(int(np.flatnonzero(fail if k else fail&rivals)[0]),len(pairs))
    a,b = pairs[j]
    route = sn.path(interval-2)
    drops = []
    restored = []
    for z in route:
        def diff(selected):
            def read(key,i):
                v = codes[key][z+2,i]
                return (v[3],)+tuple(v['xyz'.index(c)] for site,c in selected if i==site)
            return tuple(i for i in sites if read(a,i)!=read(b,i))
        loss = diff(extra[1:])
        assert len(loss)<=1
        drops.append(min(loss,default=sites[0]))
        if len(diff(extra))>=2:
            restored.append((z,diff(extra)))
    assert restored
    return a,b,route,tuple(drops),tuple(restored)


def report(source,channels,answers):
    for k,label in enumerate(('shift','joint')):
        for n,good in enumerate(answers[k]):
            print(label,n,len(good),len({s for s,_ in good}))
        s,p = min(answers[k][-1])
        print(label,s,p,8+len(p))
        print(label,witness(source,channels,k,s,p))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    src,c = prepare()
    report(src,c,search(src,c))
