"""Share one clipped integer offset per component across selected centres."""
from itertools import product
from functools import reduce
from operator import or_
import numpy as np
from patch_read import P,N,I,J,MODES,CHANNELS,data,load_model


def sites(v):
    return tuple(i for i in range(P) if v>>i&1)

ALL = (1<<P)-1
OFFSETS = tuple(product((-1,0,1),repeat=2))


def patterns(t,h):
    x = np.arange(N)
    ids = [x] if not h else [x,np.maximum(0,x-1),np.minimum(N-1,x+1)]
    q = np.stack([t[a] for a in ids],axis=-1)
    shifted = {i:(q+i).clip(0,255) for i in (-1,0,1)}
    out = np.empty((len(I),4,9),dtype=np.int32)
    for j,(a,b) in enumerate(OFFSETS):
        both = (shifted[a][I]==shifted[b][J]).all(axis=-1)
        out[:,:,j] = np.einsum('ips,p->is',both,1<<np.arange(P))
    return out


def compatible(m,local,v):
    if local:
        return ((np.bitwise_or.reduce(m,axis=2)&v)==v).all(axis=1)
    return ((m&v)==v).any(axis=2).all(axis=1)


def score(ok):
    ids = np.flatnonzero(ok)
    if not len(ids):
        return 0,0,'-'
    a = ids[np.argmax((J-I)[ids])]
    return len(ids),int(J[a]-I[a]),f'{I[a]},{J[a]}'


def losing(m,local,gap):
    # A selection fails if contained in a mask admitting one too-wide pair.
    invalid = np.zeros(ALL+1,bool)
    rows = m[J-I>gap]
    possible = np.bitwise_and.reduce(np.bitwise_or.reduce(rows,axis=2),axis=1)
    if local:
        invalid[possible] = True
    else:
        invalid[0] = bool(len(rows))
        for row,v in zip(rows,possible):
            if not v:
                continue
            group = {v}
            for component in row:
                group = {x&y for x in group for y in set(component) if x&y}
                if not group:
                    break
            if group:
                invalid[list(group)] = True
    for i in range(P):
        view = invalid.reshape(-1,2,1<<i)
        view[:,0] |= view[:,1]
    return invalid


def solve(tables,local):
    stats = [score(compatible(m,local,ALL)) for m in tables]
    bad = reduce(or_,(losing(m,local,r[1]) for m,r in zip(tables,stats)))
    valid = [int(v) for v in np.flatnonzero(~bad)]
    size = min(v.bit_count() for v in valid)
    choices = sorted((sites(v),v) for v in valid if v.bit_count()==size)
    return stats,choices


def main():
    model = load_model()
    for h in (0,1):
        tables = [patterns(data(mode,model),h) for mode in MODES]
        for name,sl in CHANNELS.items():
            subset = [m[:,sl] for m in tables]
            for local in (True,False):
                stats,choices = solve(subset,local)
                win,v = choices[0]
                if local:
                    fixed = v
                print(name,h,'local' if local else 'shared',len(win),len(choices),','.join(map(str,win)) or '-',flush=True)
                for mode,m,r in zip(MODES,subset,stats):
                    print(mode,*r,*score(compatible(m,local,fixed)),flush=True)


if __name__=='__main__':
    main()
