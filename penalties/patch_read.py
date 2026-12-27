"""Minimum registered sites preserving all code distinctions on a uniform patch."""
from itertools import combinations
import numpy as np
from codes import P,N,load_model,patch

MODES = ('neural','reference')
CHANNELS = {'rough':slice(3,4),'normal':slice(0,3),'joint':slice(0,4)}
I,J = np.triu_indices(N,1)


def data(mode,model):
    values = patch(mode,model)
    values[:,:,:3] = (values[:,:,:3]+1)/2
    return np.floor(255*values+.5).astype(int)


def masks(table,sl,h):
    x = np.arange(N)
    idx = [x] if h==0 else [x,np.maximum(0,x-1),np.minimum(N-1,x+1)]
    rows = np.concatenate([table[a,:,sl] for a in idx],axis=2)
    diff = (rows[I]!=rows[J]).any(axis=2)
    return [int.from_bytes(np.packbits(v).tobytes(),'big') for v in diff.T],len(np.unique(rows.reshape(N,-1),axis=0))


def seen(bits,sites):
    out = 0
    for i in sites:
        out |= bits[i]
    return out


def optimum(bits):
    full = seen(bits,range(P))
    for size in range(P+1):
        winners = [sites for sites in combinations(range(P),size) if seen(bits,sites)==full]
        if winners:
            return winners
    raise AssertionError


def combine(a,b):
    return [(x<<len(I))|y for x,y in zip(a,b,strict=True)]


def show(group,winners,*extras):
    print(group,len(winners[0]),len(winners),','.join(map(str,winners[0])) or '-',*extras)


def main():
    model = load_model()
    tables = [data(m,model) for m in MODES]
    for name,sl in CHANNELS.items():
        for h in (0,1):
            print(name,h)
            entries = [masks(t,sl,h) for t in tables]
            for i,(bits,distinct) in enumerate(entries):
                other = entries[1-i][0]
                winners = optimum(bits)
                lost = (seen(other,range(P))^seen(other,winners[0])).bit_count()
                show(MODES[i],winners,distinct,len(I)-seen(bits,range(P)).bit_count(),lost)
            show('both',optimum(combine(entries[0][0],entries[1][0])))


if __name__=='__main__':
    main()
