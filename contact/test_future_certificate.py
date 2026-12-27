"""Check shortest distinguishing words via pair distances and bit thresholds via suffixes."""
from itertools import product
import numpy as np
from marked_material import labels
from marked_sequence import shapes
from label_future import site


def certify(z):
    # z is a batch of tables with one integer per depth.
    # At gap d, positions run from x=0 to x=N-d. Beyond either
    # endpoint a monotone step feeds into gap d-1 at the same end.
    n = z.shape[1]-1
    limit = 4*n
    left = right = best_left = best_right = np.full(len(z),limit)
    worst = np.zeros(len(z),int)
    for d in range(1,n+1):
        diff = z[:,d:]!=z[:,:-d]
        x = np.arange(n-d+1)
        lo = np.maximum.accumulate(np.where(diff,x,(-left-1)[:,None]),axis=1)
        hi = np.minimum.accumulate(np.where(diff,x,(right+len(x))[:,None])[:,::-1],axis=1)[:,::-1]
        dist = np.minimum(x-lo,hi-x)
        # A turn cannot shorten this candidate if every directed
        # step reduces it by at most one, including saturated steps.
        assert (np.abs(np.diff(dist,axis=1))<=1).all()
        assert (dist[:,0]<=1+best_left).all() and (dist[:,-1]<=1+best_right).all()
        assert ((dist==0)==diff).all()
        left,right = -lo[:,0],hi[:,-1]-x[-1]
        best_left,best_right = dist[:,0],dist[:,-1]
        worst = np.maximum(worst,dist.max(axis=1))
    return worst


def bits(text,h,s):
    # Independent direct monotone windows and prefix accounting.
    n = len(text)-1
    pad = text[:1]*h+text+text[-1:]*h
    seq = tuple(pad[i:i+2*h+1] for i in range(n+1))
    edges = [i for i in range(n) if seq[i]!=seq[i+1]]
    total = len(set(seq))
    last = ()
    for i in sorted(edges,key=lambda i:seq[i:]):
        word = seq[i:]
        l = 0
        for a,b in zip(last,word):
            if a!=b:
                break
            l += 1
        total += sum(s[j+1-i] for j in edges if j>=i and j+2-i>l)
        last = word
    return (total-1).bit_length()


def check():
    tables = [shapes(255,k) for k in (0,64)]
    for mode,phase in product(('neural','reference'),(142,251)):
        codes = labels(mode,phase).astype(np.int64)
        for sl in (slice(3,4),slice(0,3),slice(0,4)):
            z = codes[:,:,sl] @ (256**np.arange(codes[:,:,sl].shape[2]))
            keep = z.max(axis=1)!=z.min(axis=1)
            for row,h in zip(z[keep],certify(z[keep])):
                depth,u,v,mismatch = site(row)
                assert depth==h and mismatch is None
                mapping = dict.fromkeys(row)
                ids = dict(zip(mapping,range(len(mapping))))
                text = bytes(ids[x] for x in row)
                for t,s in zip((u,v),tables):
                    full = (sum((256-i)*x if i else 256 for i,x in enumerate(s))-1).bit_length()
                    assert bits(text,t,s)==full
                    assert t==0 or bits(text,t-1,s)<full


if __name__=='__main__':
    check()
