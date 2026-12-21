"""Effect of one persistent two-site reference transposition."""
import numpy as np
from rank import PAIRS, TOL

NX,NY = 17,13
SIZE = NX*NY
PRIMARY = (12,'analytic','out')


def eligible(history):
    # Inputs are exact sixteenths of a millimetre or exact binary fractions.
    if (history.shape != (9,2,SIZE) or not np.isfinite(history).all()
            or (history<0).any()):
        raise ValueError('invalid trajectory')
    same, active = [], []
    for i in range(SIZE):
        x,y = divmod(i,NY)
        for j in (i+1,i+NY):
            u,v = divmod(j,NY)
            if j>=SIZE or (x//2,y//2)!=(u//2,v//2):
                continue
            if (x==0,x==16,y==0,y==12)!=(u==0,u==16,v==0,v==12):
                continue
            if np.array_equal(history[:,:,i],history[:,:,j]):
                same.append((i,j))
                if (history[:,0,i]!=history[:,1,i]).any():
                    active.append((i,j))
    return same,active


def site_vectors(edges,incoming):
    out = np.zeros((NX,NY,2))
    sl = slice(1,None) if incoming else slice(0,-1)
    out[sl,:,0] = edges[:208].reshape(16,13)
    out[:,sl,1] = edges[208:].reshape(17,12)
    return out.reshape(SIZE,2)


def errors(a,b,target,pairs,denominator):
    ref = np.sum((a-target)**2-(b-target)**2)/denominator
    if not pairs:
        return ref,np.empty(0)
    u,v = np.asarray(pairs).T
    diff = a-b
    shift = 2*np.sum((diff[u]-diff[v])*(target[u]-target[v]),axis=1)
    return ref,ref+shift/denominator


def classify(x):
    return np.where(np.abs(x)<=TOL,0,np.sign(x)).astype(int)


def counts(ref,values):
    before,after = classify(ref),classify(values)
    return (int(np.sum(before*after<0)), int(np.sum((before!=0)&(after==0))),
            int(np.sum((before==0)&(after!=0))))


def compute():
    import edge_code as ec
    from trace import inputs, slopes, assign, contact
    history = np.stack([contact.matched(t)[0] for t in contact.TIMES])
    pairs,active = eligible(history)
    data = {}
    for time,material,normals in inputs():
        off,on = map(slopes,normals)
        target = on-off
        for incoming in (False,True):
            field = assign(target,incoming)
            np.testing.assert_array_equal(site_vectors(field,incoming),target)
            pred = {}
            for name in ('Split','Direct','Cosine'):
                payload = ec.encode(name,field)
                assert len(payload)==214
                pred[name] = site_vectors(ec.decode(name,payload),incoming)
            for a,b in PAIRS:
                key = (time,material,'in' if incoming else 'out',a,b)
                data[key] = errors(pred[a],pred[b],target,pairs,412)
    return pairs,active,data


def location(index):
    return ','.join(map(str,divmod(index,NY)))


def report(pairs,active,data):
    print('eligible',len(pairs),'affected',len(active))
    print('seconds material edges first second registered min max reversed new_ties broken_ties')
    for key,(ref,values) in data.items():
        limits = (f'{min(values):.15e}',f'{max(values):.15e}') if len(values) else ('NA','NA')
        print(*key,f'{ref:.15e}',*limits,*counts(ref,values))
    both = np.ones(len(pairs),dtype=bool)
    for a,b in PAIRS[:2]:
        ref,v = data[(*PRIMARY,a,b)]
        assert ref < -TOL
        both &= v>TOL
    ids = np.flatnonzero(both)
    print('simultaneous',len(ids))
    if len(ids):
        first = ids[0]
        print('first',*(location(i) for i in pairs[first]))
        print('seconds material edges split_direct split_cosine')
        for time in (12,8):
            for mat in ('analytic','table','neural'):
                for edge in ('out','in'):
                    key = (time,mat,edge)
                    print(*key,*(f'{data[(*key,a,b)][1][first]:.15e}' for a,b in PAIRS[:2]))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*compute())
