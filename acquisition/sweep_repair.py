"""Time-balanced weights on the three surviving sweeps of a single branch."""
import numpy as np
import sweep_missing as old
from sweep_slots import designs


def weights(d):
    t = 2*np.array(d)-3
    keep = 1-np.eye(4)
    s = keep@t
    q = keep@(t*t)
    w = keep[:,:,None]*(q[:,None,:]-s[:,None,:]*t[None,:,:])/(3*q-s*s)[:,None,:]
    assert w.min()>=0
    return w


def repair(data,d,w):
    slot = data[:,1:]-data[:,:1]
    samples = slot[:,np.array(d),np.arange(4),:]
    intact = samples.mean(axis=1)
    balanced = np.einsum('krj,brji->bkji',w,samples)
    base = np.einsum('b,bji->ji',old.SIGNS,intact)
    delta = old.SIGNS[:,None,None,None]*(balanced-intact[:,None,:,:])
    return np.sqrt(np.mean((base+delta)**2,axis=(-2,-1)))


def counts(x,y):
    change = y-x
    return [int((change>1e-10).sum()),int((abs(change)<=1e-10).sum()),int((change< -1e-10).sum())]


def report(check=None):
    prepared = [(d,weights(d)) for _,d in designs()]
    gains = np.array([3*np.sum(w*w,axis=1) for d,w in prepared])
    print('variance',*(format(v,'.12g') for v in (gains.min(),gains.max())))
    for mode in ('reference','neural'):
        for byte in (False,True):
            for scale in (1.,.5,.25):
                data = old.images(mode,byte,scale)
                rows = []
                for d,w in prepared:
                    a,c = old.scores(data,d)
                    r = repair(data,d,w)
                    if check:
                        check(data,d,w,a,c,r)
                    rows.append([a,np.broadcast_to(c,a.shape),r])
                a,c,r = np.array(rows).transpose(1,0,2,3)
                ma,mc,mr = [z.max(axis=(1,2)) for z in (a,c,r)]
                print(mode,'byte' if byte else 'continuous',scale,
                      *(format(z.max(),'.10g') for z in (a,c,r)),
                      *counts(r,a),*counts(r,c),int((np.minimum(ma,mc)-mr>1e-10).sum()))


if __name__=='__main__':
    report()
