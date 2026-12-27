"""Bounded independent errors on registered material bytes."""
import numpy as np
from patch_read import MODES,CHANNELS,P,N,I,J,load_model,data,optimum,combine,show


def separation(table,sl,h):
    x = np.arange(N)
    idx = [x] if h==0 else [x,np.maximum(0,x-1),np.minimum(N-1,x+1)]
    readings = np.concatenate([table[a,:,sl] for a in idx],axis=2)
    return np.abs(readings[I]-readings[J]).max(axis=2)


def results(d,sites):
    amb = ~d[:,list(sites)].any(axis=1)
    return int(amb.sum()),int((J-I)[amb].max(initial=0))


def analyze(tables,sl,h):
    distances = [separation(table,sl,h) for table in tables]
    for e in (0,1):
        ds = [x>2*e for x in distances]
        masks = [[int.from_bytes(np.packbits(a).tobytes(),'big') for a in d.T] for d in ds]
        winners = optimum(combine(*masks))
        if e==0:
            clean = winners[0]
        best = min((max(results(d,[i])[1] for d in ds),i) for i in range(P))
        metrics = [(results(d,range(P)),results(d,clean)) for d in ds]
        yield e,winners,best,metrics


def main():
    model = load_model()
    tables = [data(m,model) for m in MODES]
    for name,sl in CHANNELS.items():
        for h in (0,1):
            for e,winners,best,metrics in analyze(tables,sl,h):
                print(name,h,e)
                show('both',winners,*best)
                for m,(full,clean) in zip(MODES,metrics):
                    print(m,*full,*clean)


if __name__=='__main__':
    main()
